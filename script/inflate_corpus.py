import os

DATA_DIR = "data"

def inflate_corpus(multiplier=50):
    print(f"Inflating corpus (x{multiplier})...")
    filepaths = [os.path.join(DATA_DIR, f) for f in os.listdir(DATA_DIR) if f.endswith('.txt')]
    
    for filepath in filepaths:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        with open(filepath, 'w', encoding='utf-8') as f:
            for _ in range(multiplier):
                f.write(content + "\n")
                
        print(f"File {filepath} inflated")
        

if __name__ == "__main__":
    inflate_corpus()