import torch
import torch.nn.functional as F

probabilities = torch.tensor([
    [0.20, 0.80],  # Actual SAFE, predicted RISK
    [0.80, 0.20],  # Actual RISK, predicted SAFE
])

logits = torch.log(probabilities)
labels = torch.tensor([0, 1])

standard_loss = F.cross_entropy(
    logits,
    labels,
    reduction="none",
)

weighted_loss = F.cross_entropy(
    logits,
    labels,
    weight=torch.tensor([1.0, 3.0]),
    reduction="none",
)

for index, label in enumerate(["SAFE", "RISK"]):
    print(f"\nGround truth: {label}")
    print("Standard loss:", round(standard_loss[index].item(), 4))
    print("Weighted loss:", round(weighted_loss[index].item(), 4))
