"""Render the management case from the calculated evidence."""
import html
import json
from pathlib import Path

root = Path(__file__).resolve().parents[2]
out = root / "outputs"
d = json.loads((out/"management-evidence.json").read_text())
esc = lambda x: html.escape(str(x))
labels = {"value":"市场价值系数","capital":"资本存量系数","r_squared":"R²"}
rows = "".join(f"<tr><td>{labels[k]}</td><td>{v['reference']:.3f}</td><td>{v['estimate']:.6f}</td><td>{v['absolute_difference']:.6f}</td><td class='pass'>{esc(v['status'])}</td></tr>" for k,v in d["comparison"].items())
doc = f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ReproPilot · 企业投资研究案例</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;background:#f2f5f9;color:#192b42;font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}}header{{background:#14283f;color:#fff;padding:18px 6%;font-size:22px;font-weight:700}}main{{max-width:1060px;margin:auto;padding:30px 22px}}h1{{font-size:34px;line-height:1.3;margin:8px 0}}h2{{font-size:21px;margin:0 0 12px}}section,article{{background:white;border:1px solid #dbe4ef;border-radius:14px;padding:20px;margin:14px 0}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px}}article strong{{display:block;font-size:30px;color:#12695e}}.muted{{color:#50657b}}.pass{{color:#087562;font-weight:700}}table{{border-collapse:collapse;width:100%}}td,th{{text-align:left;padding:9px;border-bottom:1px solid #dce5ef}}code{{overflow-wrap:anywhere;font-size:13px}}a{{color:#12698c}}.scroll{{overflow-x:auto}}footer{{color:#50657b;padding:12px}}
</style>
<header>ReproPilot · 管理学实证案例</header><main>
<p class="muted">企业投资研究 · 回归结果核对</p><h1>市场价值与资本存量如何关联企业投资？</h1>
<p>以通用汽车 1935–1954 年数据为例，核对论文报告的 OLS 回归结果。</p>
<div class="grid"><article><span class="muted">样本量</span><strong>{d['data']['selected_rows']}</strong>个年度观测</article>
<article><span class="muted">数值核对</span><strong>{esc(d['status']).upper()}</strong>三项均在舍入容差内</article>
<article><span class="muted">模型拟合 R²</span><strong>{d['estimates']['r_squared']:.3f}</strong>含截距的单企业 OLS</article></div>
<section><h2>01 · 变量与模型</h2><p>因变量 invest 为总投资。解释变量 value 为市场价值，capital 为厂房设备资本存量。金额单位为以 1947 年价格计的百万美元。</p>
<code>invest = α + β₁ × value + β₂ × capital + ε</code></section>
<section><h2>02 · 论文数值对照</h2><div class="scroll"><table><tr><th>指标</th><th>论文重算值</th><th>本次计算</th><th>绝对差</th><th>状态</th></tr>{rows}</table></div>
<p class="muted">论文第 3 节第 8 页给出三位小数的重算值。绝对容差为 0.0005。</p></section>
<section><h2>03 · 数据与来源</h2><p><a href="{esc(d['paper']['url'])}">The Grunfeld Data at 50</a>，Kleiber 与 Zeileis，2010。</p>
<p><a href="{esc(d['data']['source_url'])}">statsmodels Grunfeld 数据</a>，{d['data']['firms']} 家企业，共 {d['data']['rows']} 行。选取 General Motors。</p>
<p>数据 SHA-256<br><code>{esc(d['data']['sha256'])}</code></p>
<a href="management-evidence.json">查看完整证据 JSON</a></section>
<section><h2>04 · 结论与边界</h2><p>所选数据和模型得到的三个数值与论文报告的重算值一致，精度受论文舍入影响。回归系数描述样本内关联。此案例尚未复现论文的全部分析。</p></section>
<footer>ReproPilot · 管理学案例报告</footer></main></html>"""
(out/"management-case.html").write_text(doc, encoding="utf-8")
