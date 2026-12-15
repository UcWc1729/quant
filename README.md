# 基于多因子模型的烟蒂股投资策略与安全边际研究

研究区间为 2018 年 4 月至 2025 年 12 月。使用 Python 3.12，在仓库目录执行

```
python -m pip install -r requirements.txt
python main.py
```

从东方财富、腾讯证券与 Baostock 获取数据，需要网络，首次下载约 1905 个日截面及持仓行情，可能遇到限流或连接超时。历史名单及财报修订可能使重取结果与论文归档不同。若另有本地归档数据，将其置于同一目录后执行 python main.py --offline。公开仓库只提供代码。

## 结果

- R.csv 与 N.csv 为月收益及持股数。G 为经典烟蒂股，NC 为按覆盖倍数排序，M 为覆盖倍数、权益资产比和经营现金流收益率等权评分，Twin 为行业匹配组。
- H.csv、IC.csv 和 A.csv 对应持仓、因子检验及归因。
- bias.csv 记录退市补样，curves.csv 记录原样本执行情景。二者为独立检验。
- factor_summary.csv 和 wide_summary.csv 对应论文 2.9 节新增因子及扩大样本实验。
- bootstrap.csv 为配对区组抽样结果。
