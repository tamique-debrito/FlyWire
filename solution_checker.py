# solution checker for https://codex.flywire.ai/app/max_clique_challenge

import urllib.request, gzip, csv, io

def read(url):
  with urllib.request.urlopen(url) as response:
      with gzip.GzipFile(fileobj=response) as gz:
          rows = [row for row in csv.reader(io.TextIOWrapper(gz))]
          print(f"Loaded {len(rows)} rows from {url}")
          return rows
def read_local(filepath):
    with open(filepath, "rb") as f:
          rows = [row for row in csv.reader(io.TextIOWrapper(f))]
          print(f"Loaded {len(rows)} rows from {filepath}")
          return rows

# adjust these if reading from disk
read_edges = lambda: read("https://codex.flywire.ai/app/max_clique_challenge?download=edges")
read_solution = lambda: read_local("my_solution.csv") #lambda: read("https://codex.flywire.ai/app/max_clique_challenge?download=max_clique_submission_benchmark_36_127_298_623_1447_2722_5690_10704_20139_34106_57760_57760")

calc_score = lambda kis: sum(k / 2**i for i, k in enumerate(kis))
calc_density = lambda e, n: sum(1 for a, b in e if a in n and b in n) / (len(n)*(len(n)-1)/2)

def eval(rows, edges, d=12):
    kis = [0]*d
    for r in rows:
        k, δ = len(r), calc_density(edges, set(r))
        for i in range(d):
            if δ >= 1 / 2**i: kis[i] = max(kis[i], k)
        print(f"- found subgraph of size {k} with density {δ}; {kis=} {calc_score(kis)=}")
    return calc_score(kis)

s, e = read_solution(), read_edges()
print(f"Final score: {eval(s, e)}")