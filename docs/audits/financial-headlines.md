# 财报标题分组测试 · Financial headline checks

「海川科技2026年净利润同比增长20%」和「星云科技2026年净利润同比增长10%」使用了相似句式。两家公司各自披露业绩，应分为两组。换成同一家公司同一季度的两种写法，应该保留在一组。

## 如何复现

在仓库根目录使用 Python 3.10+ 和 Node.js 20+ 运行以下命令。两套测试读取[同一份样本](../../tests/fixtures/financial_headlines.json)，使用标准库即可。每次只输入一对标题，按正序和倒序各跑一次。检查组数，并确保两个输入各出现一次。

```sh
python3 -m unittest discover -s tests -p 'test_news_dedup_engine.py'
node --test tests/play.test.mjs
```

打开[在线分组工具](https://signal-brief-e8i.pages.dev/lab/play/)，点「粘贴自己的标题」，每行粘贴一个标题，再点「开始分组」。展开「查看本次分组行号」可核对每组的成员。下例来自第一对样本，期望为 `[[1],[2]]`。

```text
海川科技2026年净利润同比增长20%
星云科技2026年净利润同比增长10%
```

## 结果

表中为每对标题的组数。旧版使用提交 [616fbd7](https://github.com/ChengTang1205/signal-brief/commit/616fbd7920df9fdf55931b6e462cbc7aa829d2d5) 的代码，两个引擎在这些样本上得出相同结果。

| 虚构案例 | 预期 | 旧版 | Python 修复后 | 网页修复后 |
|---|---:|---:|---:|---:|
| 跨公司年报 | 2 | 1 | 2 | 2 |
| 跨季度财报 | 2 | 1 | 2 | 2 |
| 跨年同月份 | 2 | 2 | 2 | 2 |
| 同公司同季度改写 | 1 | 1 | 1 | 1 |
| 跨公司月营收 | 2 | 2 | 2 | 2 |
| 跨公司业绩预告 | 2 | 1 | 2 | 2 |
| 同公司跨年度 | 2 | 1 | 2 | 2 |
| 同公司同年度改写 | 1 | 1 | 1 | 1 |

[Python 引擎](../../brief_runner/news_dedup_engine.py)与[网页工具](../../brief_runner/lab/play.js)均从常见中文财报标题开头提取公司和报告期。两个已识别的主体、年份或报告期有冲突时禁止合并。其他情况仍依赖相似度。没有明示年份时不猜年份。简称、复杂标题、多家公司和省略报告期的新闻仍可能误判。

这八对是为已知问题设计的虚构回归样例，不能用来估算真实新闻准确率。整批输入时词频、导语和其他标题都可能影响结果。反馈问题时可在[分组纠错表](https://github.com/ChengTang1205/signal-brief/issues/new?template=dedup.yml)填写两三条可公开的脱敏标题、引擎版本和期望行号。请勿附上私人数据。

## Reproduce in English

Run the two commands above from a source checkout. Both implementations test the same eight synthetic Chinese headline pairs in both orders. Six pairs should split and two paraphrase pairs should stay together. Both engines went from four to eight passing pairs. This is a regression check on a fixed fixture. It cannot estimate accuracy on live news. To try a pair manually, paste the two lines above into the [browser tool](https://signal-brief-e8i.pages.dev/en/lab/play/), then choose **Group headlines**. The two issuers should appear in separate groups.
