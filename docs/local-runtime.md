# Local Runtime

The project currently uses a project-local Python virtual environment instead of a Homebrew or Conda installation.

## Bootstrap Interpreter

The `.venv` environment was created from the bundled Codex Python runtime:

`/Users/caoqingqing/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3`

## Runtime Directories

The following directories keep writable runtime state inside the project:

- `.runtime/matplotlib`
- `.runtime/prefect`
- `.runtime/ipython`
- `.runtime/jupyter`
- `.runtime/jupyter_data`
- `.runtime/jupyter_prefix`

## Environment Variables

Use these when running notebooks or Python tools that want to write under the home directory:

```bash
export MPLCONFIGDIR='/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.runtime/matplotlib'
export PREFECT_HOME='/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.runtime/prefect'
export IPYTHONDIR='/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.runtime/ipython'
export JUPYTER_CONFIG_DIR='/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.runtime/jupyter'
export JUPYTER_DATA_DIR='/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.runtime/jupyter_data'
export JUPYTER_PATH='/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.runtime/jupyter_prefix/share/jupyter'
export MPLBACKEND='Agg'
```

## Key Commands

Verify the Python stack:

```bash
'/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.venv/bin/python' -c "import duckdb, matplotlib, numpy, pandas, plotly, polars, prefect, pyarrow, scipy, seaborn, sklearn, statsmodels; print('python-stack-ok')"
```

Start JupyterLab:

```bash
MPLCONFIGDIR='/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.runtime/matplotlib' \
PREFECT_HOME='/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.runtime/prefect' \
IPYTHONDIR='/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.runtime/ipython' \
JUPYTER_CONFIG_DIR='/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.runtime/jupyter' \
JUPYTER_DATA_DIR='/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.runtime/jupyter_data' \
JUPYTER_PATH='/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.runtime/jupyter_prefix/share/jupyter' \
'/Users/caoqingqing/Documents/公司路演材料/quant-workstation/.venv/bin/jupyter' lab \
  --notebook-dir '/Users/caoqingqing/Documents/公司路演材料/quant-workstation' \
  --no-browser
```
