import csv
import re
import torch
from torch.utils.data import Dataset, DataLoader
from torch.nn.utils.rnn import pad_sequence

def clean_text(text):
    text = re.sub(r'[^\w\s]', '', text)
    return text.strip().lower()

class YCNewsDataset(Dataset):
    def __init__(self, csv_file):
        self.titles = []
        # output.csv file-la irundhu data read panrom
        with open(csv_file, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get('title'):
                    self.titles.append(clean_text(row['title']))
        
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
        words = self.titles[idx].split()
        token_ids = [self.vocab.get(w, 1) for w in words]
        return torch.tensor(token_ids, dtype=torch.long)

def collate_batch(batch):
    return pad_sequence(batch, batch_first=True, padding_value=0)

if __name__ == "__main__":
    dataset = YCNewsDataset("output.csv")
    loader = DataLoader(dataset, batch_size=4, shuffle=True, collate_fn=collate_batch)

    print(f"Total CSV Items Loaded: {len(dataset)}")
    print(f"Total Vocabulary Size: {len(dataset.vocab)} words\n")
    for tensor_batch in loader:
        print("PyTorch Tensor Batch Shape:", tensor_batch.shape)
        print("PyTorch Tensor Data:\n", tensor_batch)
        break
