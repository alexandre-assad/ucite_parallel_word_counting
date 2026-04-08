import os
import re
import time
import multiprocessing
from collections import Counter
import concurrent.futures
from joblib import Parallel, delayed
import asyncio
import cProfile
import pstats

DATA_DIR = "data"

def chunk_file(filepath, chunk_size=5000):
    with open(filepath, 'r', encoding='utf-8') as f:
        chunk = []
        for line in f:
            chunk.append(line)
            if len(chunk) >= chunk_size:
                yield "".join(chunk)
                chunk = []
        if chunk:
            yield "".join(chunk)

def map_count_text(text_chunk):
    words = re.findall(r'\b\w+\b', text_chunk.lower())
    return Counter(words)

def parallel_word_count_chunked(filepaths, num_processes=None, chunk_size=5000):
    all_chunks = []
    for filepath in filepaths:
        all_chunks.extend(list(chunk_file(filepath, chunk_size)))
        
    with multiprocessing.Pool(processes=num_processes) as pool:
        local_counts_list = pool.map(map_count_text, all_chunks)
        
    global_counts = Counter()
    for local_counts in local_counts_list:
        global_counts.update(local_counts)
        
    return global_counts

async def async_worker(name, queue, results_list):
    while True:
        filepath = await queue.get()
        local_counts = await asyncio.to_thread(map_count_words, filepath)
        results_list.append(local_counts)
        queue.task_done()

async def main_asyncio(filepaths):
    queue = asyncio.Queue()
    results_list = []
    
    for filepath in filepaths:
        queue.put_nowait(filepath)
        
    num_workers = 8
    tasks = []
    for i in range(num_workers):
        task = asyncio.create_task(async_worker(f"worker-{i}", queue, results_list))
        tasks.append(task)
        
    await queue.join()
    
    for task in tasks:
        task.cancel()
    global_counts = Counter()
    for local_counts in results_list:
        global_counts.update(local_counts)
        
    return global_counts

def asyncio_word_count(filepaths):
    return asyncio.run(main_asyncio(filepaths))

def joblib_word_count(filepaths, n_jobs=-1):
    local_counts_list = Parallel(n_jobs=n_jobs)(
        delayed(map_count_words)(filepath) for filepath in filepaths
    )
    
    global_counts = Counter()
    for local_counts in local_counts_list:
        global_counts.update(local_counts)
        
    return global_counts

def threaded_word_count(filepaths, max_workers=None):
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        local_counts_generator = executor.map(map_count_words, filepaths)
        
    global_counts = Counter()
    for local_counts in local_counts_generator:
        global_counts.update(local_counts)
        
    return global_counts

def map_count_words(filepath):
    with open(filepath, 'r', encoding='utf-8') as f:
        text = f.read()
        
    words = re.findall(r'\b\w+\b', text.lower())
    return Counter(words)

def sequential_word_count(filepaths):
    global_counts = Counter()
    for filepath in filepaths:
        local_counts = map_count_words(filepath)
        global_counts.update(local_counts)
    return global_counts

def parallel_word_count(filepaths, num_processes=None):
    with multiprocessing.Pool(processes=num_processes) as pool:
        local_counts_list = pool.map(map_count_words, filepaths)
        
    global_counts = Counter()
    for local_counts in local_counts_list:
        global_counts.update(local_counts)
        
    return global_counts

# ==========================================
# EXÉCUTION ET TESTS
# ==========================================

if __name__ == "__main__":
    if not os.path.exists(DATA_DIR):
        print(f"Directory {DATA_DIR} not found.")
        exit(1)
        
    filepaths = [os.path.join(DATA_DIR, f) for f in os.listdir(DATA_DIR) if f.endswith('.txt')]

    print("Sequential processing start...")
    start_seq = time.time()
    counts_seq = sequential_word_count(filepaths)
    end_seq = time.time()
    time_seq = end_seq - start_seq

    cpus = os.cpu_count()
    print(f"\nLaunch of parallel version (with {cpus} process)...")
    start_par = time.time()
    counts_par = parallel_word_count(filepaths, num_processes=cpus)
    end_par = time.time()
    time_par = end_par - start_par

    print("\n--- Results ---")
    print(f"Sequential time : {time_seq:.4f} seconds")
    print(f"Parallel time  : {time_par:.4f} seconds")
    
    speedup = time_seq / time_par
    print(f"Speed-up         : {speedup:.2f}x")

    if counts_seq == counts_par:
        print("\nSuccess : Both method have same count")
        print(f"Number unique words : {len(counts_par)}")
    else:
        print("\nError : Not same number of words counted.")

    print(f"\nLaunch of threads version (with {cpus} threads)...")
    start_thread = time.time()
    counts_thread = threaded_word_count(filepaths, max_workers=cpus)
    end_thread = time.time()
    time_thread = end_thread - start_thread
    
    print(f"Threads time   : {time_thread:.4f} seconds")
    print(f"Speed-up Threads : {(time_seq / time_thread):.2f}x")
    
    print(f"\nLaunch of joblib version...")
    start_joblib = time.time()
    counts_joblib = joblib_word_count(filepaths, n_jobs=-1)
    end_joblib = time.time()
    time_joblib = end_joblib - start_joblib
    
    print(f"Joblib time    : {time_joblib:.4f} seconds")
    print(f"Speed-up Joblib : {(time_seq / time_joblib):.2f}x")

    print(f"\nLaunch of asyncio version...")
    start_async = time.time()
    counts_async = asyncio_word_count(filepaths)
    end_async = time.time()
    time_async = end_async - start_async
    
    print(f"Asyncio time   : {time_async:.4f} seconds")
    print(f"Speed-up Asyncio : {(time_seq / time_async):.2f}x")
    
    if counts_seq == counts_async:
        print("Success : Asyncio have the same count of words")

    # --- NOUVELLES MESURES POUR LE RAPPORT ---
    
    print(f"\nLaunch of optimal chunking version (5000 lines/chunk)...")
    start_chunk = time.time()
    counts_chunk = parallel_word_count_chunked(filepaths, num_processes=cpus, chunk_size=5000)
    end_chunk = time.time()
    time_chunk = end_chunk - start_chunk
    
    print(f"Chunked time   : {time_chunk:.4f} seconds")
    print(f"Speed-up Chunked: {(time_seq / time_chunk):.2f}x")
    if counts_seq == counts_chunk:
        print("Success : Chunked version has the same count of words")

    print("\n--- Advanced Profiling (cProfile) on Sequential version ---")
    profiler = cProfile.Profile()
    profiler.enable()
    sequential_word_count(filepaths)
    profiler.disable()
    
    stats = pstats.Stats(profiler).sort_stats('cumtime')
    stats.print_stats(5) 