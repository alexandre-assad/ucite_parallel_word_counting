import os
import re
import time
from collections import Counter

DATA_DIR = "data"

def map_count_words(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        text = f.read()

    words = re.findall(r'\b\w+\b', text.lower())
    
    return Counter(words)

def sequential_word_count(directory):
    global_counts = Counter()
    
    if not os.path.exists(directory):
        return global_counts
        
    filepaths = [os.path.join(directory, f) for f in os.listdir(directory) if f.endswith('.txt')]
    
    for filepath in filepaths:
        local_counts = map_count_words(filepath)
        
        global_counts.update(local_counts)
        
    return global_counts

if __name__ == "__main__":
    print("Start sequential processing")
    
    start_time = time.time()
    final_counts = sequential_word_count(DATA_DIR)
    end_time = time.time()
    
    execution_time = end_time - start_time
    
    print("\n--- Results ---")
    print(f"Execution time : {execution_time:.4f} seconds")
    print(f"Number of unique words : {len(final_counts)}")
    print(f"10 most common words : {final_counts.most_common(10)}")