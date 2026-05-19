"""Wrapper around test_magician_planning.py that patches torch incompatibilities."""
import torch

_orig = torch.cuda.memory_summary
def _safe_memory_summary(*args, **kwargs):
    try:
        return _orig(*args, **kwargs)
    except Exception:
        return ""
torch.cuda.memory_summary = _safe_memory_summary

import argparse
from macarons.testers.magician_planning import *

dir_path = os.path.abspath(os.path.dirname(__file__))
test_configs_dir = os.path.join(dir_path, "./configs/test/")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('-c', '--config', type=str, default="test_local_config.json")
    args = parser.parse_args()

    params_name = os.path.join(test_configs_dir, args.config)
    test_params = load_params(params_name)

    with torch.no_grad():
        run_magician_test(
            params_name=test_params.params_name,
            model_name=test_params.model_name,
            results_json_name=test_params.results_json_name,
            numGPU=test_params.numGPU,
            test_scenes=test_params.test_scenes,
            test_resolution=test_params.test_resolution,
            use_perfect_depth_map=test_params.use_perfect_depth_map,
            compute_collision=test_params.compute_collision,
            load_json=test_params.load_json,
            dataset_path=test_params.dataset_path,
            test_params=test_params,
        )
