# Global Response Benchmark · GRB

[在线排行榜](https://vit-1444.github.io/GRB/) · [下载 JSON](https://vit-1444.github.io/GRB/grb.json)

[English](README.en.md) · [部署与审核](DEPLOY.md) · MIT

GRB 衡量中国模型发布后海外厂商可核验的公开反应。它不测模型能力，也不能凭时间先后证明竞争因果。第一期仅回测 DeepSeek-R1，暂无通过人工审核的窗口内记录。

## 本地运行

Python 3.11+，仅依赖标准库。在仓库根目录执行

```sh
python -m unittest -v
python grb.py
python -m http.server 8000 --directory site --bind 127.0.0.1
```

访问 http://127.0.0.1:8000 或直接打开 site/index.html。构建从 JSON 重建 grb.sqlite 的 models、events 和 queue 表。网站导出 grb.json、models.csv、events.csv。JSON 保留原文，CSV 对可能被表格解析为公式的文本加单引号。不要直接改数据库。

## v1.0 计分

以官方发布为零点，事件发生时间决定权重，新闻时间仅供核查。按 UTC 比较带时区的 ISO 8601 时间。[0,24]、(24,72]、(72,168] 小时分别乘 1、0.8、0.6。发布前及超窗事件不参与覆盖或排行。

|行为|基础分|
|---|---:|
|官方人员公开提及|1|
|高管公开评价|2|
|专门技术分析|3|
|针对性调价|5|
|针对性开放付费功能|6|
|针对性发布竞争模型|8|
|明确调整研发战略|10|

官方明确承认受影响、可靠直接证据、间接证据、仅时间接近分别乘 1、0.7、0.3、0。明确点名可直接支持评价行为，不能据此推断战略变化。多个报道描述同一行动时合并原始证据。

事件分 = 基础分 × 时间权重 × 因果权重。按模型和海外厂商分组，仅取已通过事件最高分。GRB = 100 × 最高分之和 / (配置海外厂商数 × 最高基础分)，最终保留两位小数。无合格证据显示未知，已核实仅时间接近可记 0。部分覆盖时保留完整分母，结果是下限。覆盖数为有合格记录的厂商数。

## R1 回测审计

[Yann LeCun 的原帖](https://www.linkedin.com/posts/yann-lecun_to-people-who-see-the-performance-of-deepseek-activity-7288591087751884800-I3sN)提到 DeepSeek，未明确点名 R1。[TechCrunch 报道](https://techcrunch.com/2025/01/26/deepseek-gets-silicon-valley-talking/)将其置于 R1 发布背景下。以 LinkedIn 活动 ID 右移 22 位估算发帖 Unix 毫秒。暂列间接证据，待人工核查时间及关联性，未计入总分。

[官方公告](https://deepseek.com/en/news/deepseek-r1/)确认发布日。[发布帖](https://x.com/deepseek_ai/status/1881318130334814301)与[公开课引用](https://taoyds.github.io/assets/courses/COMP3361-25spring-lec01.pdf#page=4)对应。以该帖作为可复查的发布时点，窗口为 2025-01-20 12:29:30.129 至 01-27 12:29:30.129 UTC。

[Axios](https://www.axios.com/2025/01/28/altman-deepseek-r1-ai-models-openai)链接至 [Sam Altman 首帖](https://x.com/sama/status/1884066337103962416)，[另一份报道](https://www.investing.com/news/stock-market-news/openai-ceo-altman-call-deepseek-r1-impressive-for-its-price-3833336)佐证引文。原帖直接访问受限，未作人工签核。公开发帖本身就是事件，故 occurred 与 published 均为原帖时间。毫秒用 X 帖子 ID 解码，Unix 毫秒 = (int(id) >> 22) + 1288834974657。该评价约在第 182 小时，超窗。此回测不代表完整历史搜索。

## 扩展与复现

config.json 管理国内厂商、海外分母、订阅源和规则版本。data/models.json 添加唯一模型名、所属厂商、发布时间、来源及检索别名。删除厂商前同步处理当前数据引用。复制 rules/1.0.json 为新版本并修改 version 和配置，不覆盖旧文件。hours 最后一档决定窗口。改变算法时保留旧版本分支和测试。

每次构建按输入 SHA-256 前 12 位生成 history 快照，保存配置、原始记录、规则和结果。再次运行会逐份校验并重算，差异终止构建。提交快照和对应代码，按 Git 提交可还原旧环境。页面版本选择器按快照 ID 切换，下载始终指向最新构建。

代码采用 MIT。引用及链接内容权利归原作者。提交证据请使用最短必要引文并提供可追溯链接。
