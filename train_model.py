import csv
import re
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.nn.utils.rnn import pad_sequence

def clean_text(text):
    text = re.sub(r'[^\w\s]', '', text)
    return text.strip().lower()

class YCTextClassifierDataset(Dataset):
    def __init__(self, csv_file):
        self.titles = []
        self.labels = []
        tech_keywords = {'ai', 'nvidia', 'grok', 'chips', 'inference', 'electric', 'aircraft', 'software', 'coding'}

        # utf-8-sig use panna LibreOffice/Excel BOM issue varaadhu
        with open(csv_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get('title'):
                    cleaned = clean_text(row['title'])
                    self.titles.append(cleaned)
                    words = set(cleaned.split())
                    label = 1 if words.intersection(tech_keywords) else 0
                    self.labels.append(label)

        self.vocab = {"<PAD>": 0, "<UNK>": 1}
        idx = 2
        for title in self.titles:
            for word in title.split():
                if word not in self.vocab:
                    self.vocab[word] = idx
                    idx += 1

    def __len__(self):
        return len(self.titles)

    def __getitem__(self, idx):
        token_ids = [self.vocab.get(w, 1) for w in self.titles[idx].split()]
        return torch.tensor(token_ids, dtype=torch.long), torch.tensor(self.labels[idx], dtype=torch.float)

def collate_batch(batch):
    texts, labels = zip(*batch)
    padded_texts = pad_sequence(texts, batch_first=True, padding_value=0)
    return padded_texts, torch.stack(labels)

class SimpleTextModel(nn.Module):
    def __init__(self, vocab_size, embed_dim=16):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.fc = nn.Linear(embed_dim, 1)
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        embedded = self.embedding(x)
        pooled = embedded.mean(dim=1)
        return self.sigmoid(self.fc(pooled)).squeeze(1)

if __name__ == "__main__":
    dataset = YCTextClassifierDataset("output.csv")
    
    if len(dataset) == 0:
        print("Error: output.csv empty-ah irukku! Modhalla crawler run panni data collect pannunga.")
        exit()

    loader = DataLoader(dataset, batch_size=4, shuffle=True, collate_fn=collate_batch)
    model = SimpleTextModel(len(dataset.vocab))
    criterion = nn.BCELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.05)

    print(f"Training PyTorch Model on {len(dataset)} CSV rows...\n")
    for epoch in range(20):
        total_loss = 0
        for texts, labels in loader:
            optimizer.zero_grad()
            predictions = model(texts)
            loss = criterion(predictions, labels)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
        if (epoch + 1) % 5 == 0:
            print(f"Epoch {epoch+1}/20 | Loss: {total_loss:.4f}")

    test_title = "nvidia builds new ai chips for startups"
    test_tokens = torch.tensor([[dataset.vocab.get(w, 1) for w in test_title.split()]])
    score = model(test_tokens).item()
    category = "AI / Tech" if score > 0.5 else "Startup / Essay"
    print(f"\nTest Headline: '{test_title}'")
    print(f"Prediction: {category} (Confidence: {score:.2f})")
