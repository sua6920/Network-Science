import torch
from torch import nn
from torchvision.datasets import MNIST
from torchvision.transforms import ToTensor
from torch.utils.data import DataLoader, random_split
for epoch in range(1, 6):

    epoch_loss = 0.0
    for batch_index, (images, labels) in enumerate(train_loader, start=1):
        optimizer.zero_grad()
        output = model(images)
        batch_loss = criterion(output, labels)
        batch_loss.backward()

        neuron_gradients = {}
        for layer, first_node in layers:
            for neuron_index in range(layer.out_features):
                node_name = f"n{first_node + neuron_index}"
                neuron_gradients[node_name] = {
                    "weight": layer.weight.grad[neuron_index].detach().cpu().clone(),
                    "bias": layer.bias.grad[neuron_index].detach().cpu().clone(),
                }

        epoch_gradients.append({
            "batch": batch_index,
            "loss": batch_loss.item(),
            "neurons": neuron_gradients,
        })
        optimizer.step()
        epoch_loss += batch_loss.item()

    gradient_history.append(epoch_gradients)
    print(f"Epoch {epoch}: loss={epoch_loss / len(train_loader):.4f}")


print(gradient_history)

torch.save(gradient_history, "neuron_gradients.pt")


model.eval)
