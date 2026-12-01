"""Prepare verified PaddlePaddle model archives for a GitHub Release."""

import argparse
from hashlib import file_digest
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_STORED, ZipFile


ROOT = Path(__file__).resolve().parent
# Official Hugging Face revision and SHA-256 of the main weights at that revision.
MODELS = {
    "PicoDet_layout_1x_table": (
        "a85fc8c201fff0db451cde0d6664976fcc05f8ac",
        "e4c8c1bc39ccd51fb9661fd0b5fc1aee0c8b4772a8c4c013e960be7340610924",
    ),
    "PP-LCNet_x1_0_table_cls": (
        "2fa6323e7dab88fa883081db1460995f46af2922",
        "d0224afd9cfddf22da17407c6c78491baaa1f25922fbb312c9b0d2037c802db0",
    ),
    "SLANet_plus": (
        "bae6e5f8c3c4e7da0c0b7639fdf3228fe76184e2",
        "012986b0e2bfe90410618bfb4b7cf4fcb6c978caefd84c63c2934f8387b09ab8",
    ),
    "RT-DETR-L_wired_table_cell_det": (
        "e2bd53c06b3a815d86acbf5c6779dada58819cfe",
        "357321c2845f0a035e8d118622649685a3cdb89d28b09a64e45a5a3df7a9fedc",
    ),
    "RT-DETR-L_wireless_table_cell_det": (
        "25ca86356a601c877476bb0dcc5fd09153d9d64d",
        "c0f8c9ea07be8916ece73a8acf807bd21aed3ef11969b319c2dccb2406774c34",
    ),
    "SLANeXt_wired": (
        "763069fcda6a065f2171753205a32bf899a88d15",
        "ff0362a30f707fa7d27d8453c4396b992fca287377a42d01515bca6eeb3908f5",
    ),
    "PP-Chart2Table": (
        "c3b56301c8bd63a82bcc602927e0f797d9f38096",
        "84a6990436ddd55e03acdb44048ff6484aa53619f41412eda2e277df79ea2de6",
    ),
}
COMMON = (".gitattributes", "README.md", "config.json", "inference.yml")


def model_files(model):
    if model == "PP-Chart2Table":
        return COMMON + (
            "added_tokens.json", "generation_config.json", "qwen.tiktoken",
            "special_tokens_map.json", "tokenizer_config.json", "model_state.pdparams",
        )
    return COMMON + ("inference.json", "inference.pdiparams")


def locally_complete(folder, files, digest):
    if not all((folder / name).is_file() and (folder / name).stat().st_size for name in files):
        return False
    with (folder / files[-1]).open("rb") as weights:
        return file_digest(weights, "sha256").hexdigest() == digest


def prepare(model, offline):
    revision, digest = MODELS[model]
    folder = ROOT / model
    files = model_files(model)
    if not locally_complete(folder, files, digest):
        if offline:
            raise ValueError(f"{model}: missing files or weight checksum mismatch")
        from huggingface_hub import snapshot_download

        snapshot_download(
            repo_id=f"PaddlePaddle/{model}", revision=revision, local_dir=folder,
            allow_patterns=list(files), token=False,
        )
        if not locally_complete(folder, files, digest):
            raise ValueError(f"{model}: downloaded snapshot failed validation")

    output = ROOT / "release-assets"
    output.mkdir(exist_ok=True)
    target = output / f"{model}.zip"
    with NamedTemporaryFile(dir=output, suffix=".tmp", delete=False) as temp:
        temporary = Path(temp.name)
    try:
        with ZipFile(temporary, "w", compression=ZIP_STORED) as archive:
            for name in files:
                archive.write(folder / name, f"{model}/{name}")
            archive.write(ROOT / "MODEL-LICENSE.txt", f"{model}/LICENSE.txt")
            archive.comment = (
                f"Source: https://huggingface.co/PaddlePaddle/{model}/tree/{revision}\n"
                f"SHA-256 ({files[-1]}): {digest}"
            ).encode("ascii")
        with ZipFile(temporary) as archive:
            bad_file = archive.testzip()
            if bad_file:
                raise ValueError(f"ZIP verification failed for {bad_file}")
        if temporary.stat().st_size >= 2 * 1024**3:
            raise ValueError(f"{model}: archive exceeds the GitHub Release asset limit")
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    print(f"Verified {target.name} ({target.stat().st_size:,} bytes)", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("models", nargs="*", help="model names (default: all seven)")
    parser.add_argument("--offline", action="store_true", help="use local files only")
    args = parser.parse_args()
    for model in args.models:
        if model not in MODELS:
            parser.error(f"unknown model: {model}")
    for model in args.models or MODELS:
        prepare(model, args.offline)
