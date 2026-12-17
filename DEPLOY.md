# 审核与 GitHub Pages 部署

1. 将仓库推送到 GitHub 的 main 分支。在 Settings → Pages → Build and deployment 选择 GitHub Actions。启用 Actions 并允许工作流写入仓库。当前工作流需要机器人可向 main 写入 data/queue.json 和 history。若禁止直接推送，需改为通过 PR 合并这两类文件。
2. 首次推送自动测试、构建和发布。Actions → GRB → Run workflow 可立即执行采集。定时任务每六小时运行一次，按 UTC 第 17 分钟调度。查看日志中的 Feed unavailable，全部失败会退出，已发布榜单保留。PR 只测试构建。
3. 检查部署作业输出的 Pages 地址，确认模型详情、语言切换、历史选择和三个下载可用。无需域名或 API 密钥。不要提交私密信息，历史快照与事件记录公开。

## 线索到正式事件

另已配置六家厂商相关 GitHub 项目的 Releases Atom 订阅，匹配版本说明正文。订阅仅用于找线索，SDK 更新不自动代表厂商的竞争行动。

- 本地运行 `python collect.py`。默认匹配 OpenAI、DeepMind、TechCrunch 订阅标题或摘要中的模型名称及别名，以模型和 URL 去重。订阅仅覆盖近期内容，不保证历史完整。可添加 GitHub Releases Atom 等 HTTPS 源。未接入社交平台 API，官方社交帖及未覆盖厂商需人工补录。
- data/queue.json 是线索收件箱。优先追溯官方博客、新闻稿、账号和 GitHub 原文，再用可信媒体交叉核对。检查身份、时区、版本、是否已有发布计划及是否重复。无证据保留 null，拒绝的线索标 rejected 并保留以防重复导入。
- 将可核查线索按 data/events.json 现有字段录入，先标 pending。url 指原始来源，reference 可附佐证。published 为所引原文发布时间，occurred 为行动时间。category 和 evidence 使用规则文件对应英文键。points 在构建时计算，待审分值仅供复核。
- 人工审核人确认后将 status 改为 approved，补 reviewer 及带时区的 reviewed_at。驳回使用 rejected。同步标记队列线索已处理，运行测试和构建并提交。合并至 main 自动重新计分。字段校验无法验证审核人身份，建议对事件和规则文件启用独立代码审查。
- 回滚时恢复目标提交的配置、规则、数据和兼容代码，保留已有快照并重新构建。

## Deployment in English

Push main to GitHub, enable Actions and select GitHub Actions as the Pages source. Allow the workflow to commit queue and history updates to main. With strict branch protection, adapt the commit step to use pull requests. Run GRB manually or wait for the six-hour schedule. Review leads against primary sources, copy verified records into data/events.json and supply reviewer and reviewed_at on approval. Merge to rebuild and deploy. Check the deployment URL and feed warnings. Social posts need manual entry. All published records and snapshots are public.
