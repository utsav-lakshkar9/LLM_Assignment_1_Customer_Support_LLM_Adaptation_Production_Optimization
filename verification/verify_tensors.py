import torch

print("PyTorch Version:", torch.__version__)
print("MPS Available:", torch.backends.mps.is_available())

if torch.backends.mps.is_available():
    x = torch.ones((2, 2), device="mps", dtype=torch.bfloat16)
    print("BF16 Test:", x @ x)