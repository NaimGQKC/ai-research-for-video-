"""Store the image coder (sd-vae-ft-mse) at the 16 bits we run it at, and prove that nothing changes.  shrink_vae.py OUT_DIR   (latentsync16 python)"""
import os, sys, torch
from diffusers import AutoencoderKL
O = sys.argv[1]; L = lambda p: AutoencoderKL.from_pretrained(p, torch_dtype=torch.float16, local_files_only=True)
a = L("stabilityai/sd-vae-ft-mse"); a.save_pretrained(O, safe_serialization=True); b = L(O); A, B = a.state_dict(), b.state_dict()
assert A.keys() == B.keys() and all(A[k].dtype == B[k].dtype and torch.equal(A[k], B[k]) for k in A), "weights differ"
assert {k: v for k, v in a.config.items() if k[0] != "_"} == {k: v for k, v in b.config.items() if k[0] != "_"}, "settings differ"
torch.manual_seed(0); x = (torch.rand(1, 3, 512, 512) * 2 - 1).half().cuda(); R = []
for m in (a, b):
    m.cuda().eval()
    with torch.no_grad(): z = m.encode(x).latent_dist.mode(); R.append((z.cpu(), m.decode(z).sample.cpu()))
    m.cpu()
print("tensors", len(A), "all equal; coded picture equal", torch.equal(R[0][0], R[1][0]), "decoded equal", torch.equal(R[0][1], R[1][1])); print({f: round(os.path.getsize(os.path.join(O, f)) / 1e6, 1) for f in os.listdir(O)}, "MB")
