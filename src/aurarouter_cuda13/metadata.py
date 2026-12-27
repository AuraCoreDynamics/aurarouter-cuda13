"""Backend metadata for AuraRouter"""

METADATA = {
    "package_name": "aurarouter-cuda13",
    "flavor": "CUDA 13.1 (sm_120)",
    "compute_type": "GPU (NVIDIA)",
    "llama_cpp_build": "b13171",
    "is_gpu": True
}

def get_info():
    return METADATA
