# PaddleOCR 表格模型收藏

本仓库归档 PaddlePaddle 官方发布的七个表格与图表模型。每个模型独立打包，保留权重、配置和上游模型卡。[发布附件](https://github.com/yangjian686868-afk/paddleocr-table-models/releases)可按模型下载。权重的 SHA-256 和上游版本记录在 `prepare_models.py` 中。

| 模型 | 用途 | 官方来源 |
| --- | --- | --- |
| PicoDet_layout_1x_table | 定位页面中的表格区域 | [模型卡](https://huggingface.co/PaddlePaddle/PicoDet_layout_1x_table) |
| PP-LCNet_x1_0_table_cls | 区分有线表与无线表 | [模型卡](https://huggingface.co/PaddlePaddle/PP-LCNet_x1_0_table_cls) |
| SLANet_plus | 识别表格结构 | [模型卡](https://huggingface.co/PaddlePaddle/SLANet_plus) |
| RT-DETR-L_wired_table_cell_det | 检测有线表格中的单元格 | [模型卡](https://huggingface.co/PaddlePaddle/RT-DETR-L_wired_table_cell_det) |
| RT-DETR-L_wireless_table_cell_det | 检测无线表格中的单元格 | [模型卡](https://huggingface.co/PaddlePaddle/RT-DETR-L_wireless_table_cell_det) |
| SLANeXt_wired | 识别有线表格结构 | [模型卡](https://huggingface.co/PaddlePaddle/SLANeXt_wired) |
| PP-Chart2Table | 将图表还原为表格数据 | [模型卡](https://huggingface.co/PaddlePaddle/PP-Chart2Table) |

使用 Python 3.11 或更高版本可在本地重建附件。在本目录运行 `python -m pip install huggingface_hub`，再运行 `python prepare_models.py`。仅下载某个模型时，将上表中的模型名作为参数。脚本校验权重后生成 `release-assets/<模型名>.zip`。模型的用法和许可见各自的官方模型卡。
