# Dataset

| | |
|:--|:--|
| Name | Contoso Data Generator V2, ready-to-use CSV set "csv-100k" |
| Publisher | SQLBI, [github.com/sql-bi/Contoso-Data-Generator-V2-Data](https://github.com/sql-bi/Contoso-Data-Generator-V2-Data) |
| Download | [csv-100k.7z](https://github.com/sql-bi/Contoso-Data-Generator-V2-Data/releases/download/ready-to-use-data/csv-100k.7z) (stored here unchanged as `raw/contoso-v2-csv-100k.7z`) |
| SHA-256 | `f05a4a9010e6bb0f52845e7850cc114b5cd8df24dec623b475f74c702057944b` |
| License | MIT, Copyright (c) 2024 SQLBI ([LICENSE-contoso-data.txt](LICENSE-contoso-data.txt)) |
| Nature | **Synthetic** data, generated to resemble a real electronics retailer. Customer names and addresses are fictional; this project does not load them. |

Tables used: `sales` (223,974 lines), `product` (2,517), `store` (74), `customer` (104,990; only key, gender, country and birthday are loaded).
If the archive is missing, `src/retail_insights/data.py` downloads it from the link above.
