# anrw26-nixnet-evaluation

Benchmarks comparing network testbed tools (bash/iproute2, nixnet, mininet, containerlab) on setup time and peak memory usage as the number of nodes scales.

## Usage

```sh
nix develop
cd nodes
sudo make all      # timing benchmarks
sudo make all-mem  # memory benchmarks
```

Results are written to `nodes/out/`. Run `nodes/analysis/setup_time.py` and `nodes/analysis/memory.py` inside the `nix develop` shell to generate plots.
