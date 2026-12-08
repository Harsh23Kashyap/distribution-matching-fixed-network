"""Distribution matching (Zhao and Bilen, WACV 2023) on MNIST, seeded for reruns.

The ConvNet and the DSA augmentation come unchanged from the upstream MIT code in
src/third_party. This module replaces the upstream time-based seeds with seeds derived
from one run seed, adds the fixed-network arm, and adds a held-out embedding probe.
"""
import gzip
import os
import sys
import time

import numpy as np
import torch
import torch.nn as nn

THIRD_PARTY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "third_party")
sys.path.insert(0, THIRD_PARTY)
from networks import ConvNet  # noqa: E402


def _load_upstream_utils():
    """Load third_party/utils.py with one change for torch 2.x: the Siamese branches write
    `x[:] = x[0]`, which torch 2.x rejects as an aliased in-place copy, so x[0] is cloned
    first. The file on disk stays verbatim."""
    import re
    import types
    with open(os.path.join(THIRD_PARTY, "utils.py"), encoding="utf-8") as f:
        src = f.read()
    patched, n = re.subn(r"^(\s*)(\w+)\[:\] = \2\[0\]$", r"\1\2[:] = \2[0].clone()", src, flags=re.M)
    if n != 10:
        raise RuntimeError(f"expected 10 Siamese assignments in upstream utils.py, found {n}")
    mod = types.ModuleType("upstream_utils")
    mod.__file__ = os.path.join(THIRD_PARTY, "utils.py")
    exec(compile(patched, mod.__file__, "exec"), mod.__dict__)
    return mod


_utils = _load_upstream_utils()
DiffAugment, ParamDiffAug = _utils.DiffAugment, _utils.ParamDiffAug

MEAN, STD = 0.1307, 0.3081
STRATEGY = "color_crop_cutout_flip_scale_rotate"
NUM_CLASSES = 10


def load_idx(path):
    with gzip.open(path, "rb") as f:
        raw = f.read()
    magic = int.from_bytes(raw[:4], "big")
    ndim = magic & 0xFF
    dims = [int.from_bytes(raw[4 + 4 * i:8 + 4 * i], "big") for i in range(ndim)]
    return np.frombuffer(raw, dtype=np.uint8, offset=4 + 4 * ndim).reshape(dims)


def load_mnist(root):
    def images(name):
        x = torch.from_numpy(load_idx(os.path.join(root, name)).astype(np.float32) / 255.0)
        return ((x - MEAN) / STD).unsqueeze(1)

    def labels(name):
        return torch.from_numpy(load_idx(os.path.join(root, name)).astype(np.int64))

    return (images("train-images-idx3-ubyte.gz"), labels("train-labels-idx1-ubyte.gz"),
            images("t10k-images-idx3-ubyte.gz"), labels("t10k-labels-idx1-ubyte.gz"))


def make_net(seed):
    torch.manual_seed(seed)
    return ConvNet(channel=1, num_classes=NUM_CLASSES, net_width=128, net_depth=3, net_act="relu",
                   net_norm="instancenorm", net_pooling="avgpooling", im_size=(28, 28))


def embed_fn(net):
    """ConvNet.embed with reshape instead of view: torch 2.x returns a non-contiguous feature
    map for a batch of one image, which view rejects."""
    return lambda x: net.features(x).reshape(x.shape[0], -1)


def init_synthetic(x_train, y_train, ipc, rng):
    idx = [rng.choice(np.flatnonzero(y_train.numpy() == c), ipc, replace=False) for c in range(NUM_CLASSES)]
    idx = np.concatenate(idx)
    return x_train[idx].clone(), torch.arange(NUM_CLASSES).repeat_interleave(ipc), idx


def class_index(y_train):
    y = y_train.numpy()
    return [np.flatnonzero(y == c) for c in range(NUM_CLASSES)]


def dm_loss(embed, x_train, per_class, syn, ipc, batch_real, rng, param, augment=True):
    loss = torch.tensor(0.0)
    for c in range(NUM_CLASSES):
        real = x_train[rng.choice(per_class[c], batch_real, replace=False)]
        s = syn[c * ipc:(c + 1) * ipc]
        if augment:
            seed = int(rng.integers(0, 100000))
            real = DiffAugment(real, STRATEGY, seed=seed, param=param)
            s = DiffAugment(s, STRATEGY, seed=seed, param=param)
        loss = loss + torch.sum((embed(real).detach().mean(0) - embed(s).mean(0)) ** 2)
    return loss


def condense(x_train, y_train, ipc, iterations, batch_real, seed, net_mode="fresh", log=None):
    """Return the initial and the condensed synthetic set. net_mode is 'fresh' (one new random
    network per iteration, as in the paper) or 'fixed' (one random network for every iteration)."""
    if net_mode not in ("fresh", "fixed"):
        raise ValueError(net_mode)
    rng = np.random.default_rng(seed)
    syn0, labels, idx = init_synthetic(x_train, y_train, ipc, rng)
    syn = syn0.clone().requires_grad_(True)
    opt = torch.optim.SGD([syn], lr=1.0, momentum=0.5)
    per_class = class_index(y_train)
    param = ParamDiffAug()
    fixed_seed = int(rng.integers(0, 2**31 - 1))
    t0 = time.time()
    for it in range(iterations):
        net_seed = fixed_seed if net_mode == "fixed" else int(rng.integers(0, 2**31 - 1))
        net = make_net(net_seed)
        net.train()
        for p in net.parameters():
            p.requires_grad = False
        loss = dm_loss(embed_fn(net), x_train, per_class, syn, ipc, batch_real, rng, param)
        opt.zero_grad()
        loss.backward()
        opt.step()
        if log is not None and (it % 50 == 0 or it == iterations - 1):
            log({"it": it, "loss": float(loss.item()) / NUM_CLASSES, "seconds": round(time.time() - t0, 2)})
    return syn0.detach(), syn.detach(), labels, idx.tolist()


def heldout_mmd(x_train, y_train, syn, ipc, probe_seeds, batch_real, seed):
    """Mean class-wise squared distance of mean embeddings under random networks never used in
    condensation, without augmentation: the mechanism probe for the fixed-network arm."""
    rng = np.random.default_rng(seed)
    per_class = class_index(y_train)
    vals = []
    with torch.no_grad():
        for s in probe_seeds:
            net = make_net(s)
            net.train()
            vals.append(float(dm_loss(embed_fn(net), x_train, per_class, syn, ipc, batch_real, rng, None,
                                      augment=False)) / NUM_CLASSES)
    return float(np.mean(vals))


def evaluate(syn, labels, x_test, y_test, net_seed, epochs, lr=0.01, batch=256):
    """Train one random ConvNet on the synthetic set with DSA augmentation, as upstream
    evaluate_synset does (SGD momentum 0.9, weight decay 5e-4, lr divided by 10 after half),
    and return test accuracy."""
    net = make_net(net_seed)
    param = ParamDiffAug()
    crit = nn.CrossEntropyLoss()
    opt = torch.optim.SGD(net.parameters(), lr=lr, momentum=0.9, weight_decay=0.0005)
    g = torch.Generator().manual_seed(net_seed)
    for ep in range(epochs + 1):
        net.train()
        order = torch.randperm(len(labels), generator=g)
        for i in range(0, len(order), batch):
            j = order[i:i + batch]
            out = net.classifier(embed_fn(net)(DiffAugment(syn[j], STRATEGY, param=param)))
            loss = crit(out, labels[j])
            opt.zero_grad()
            loss.backward()
            opt.step()
        if ep == epochs // 2 + 1:
            lr *= 0.1
            opt = torch.optim.SGD(net.parameters(), lr=lr, momentum=0.9, weight_decay=0.0005)
    net.eval()
    correct = 0
    with torch.no_grad():
        for i in range(0, len(y_test), 1000):
            correct += int((net.classifier(embed_fn(net)(x_test[i:i + 1000])).argmax(1) == y_test[i:i + 1000]).sum())
    return correct / len(y_test)
