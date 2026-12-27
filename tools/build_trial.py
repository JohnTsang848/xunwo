"""从完整版裁出试用版 index.html：只改构建开关与标题，其余代码同源。

用法：
    python3 tools/build_trial.py                       # 默认 八字测算.html -> index.html
    python3 tools/build_trial.py --src 粤芽推测-1.0.0.html --out index.html
"""
import argparse
import re
import sys

ap = argparse.ArgumentParser()
ap.add_argument('--src', default='八字测算.html', help='完整版 HTML 路径')
ap.add_argument('--out', default='index.html', help='输出的试用版路径')
a = ap.parse_args()

html = open(a.src, encoding='utf-8').read()
if "const BUILD_MODE = 'full';" not in html:
    sys.exit('源文件不是完整版：找不到 BUILD_MODE = \'full\'')

# 1) 关掉 IQ / EQ、解锁入口与不限次额度
html = html.replace("const BUILD_MODE = 'full';", "const BUILD_MODE = 'trial';", 1)

# 2) 清空内嵌授权公钥（入口本来就隐藏，双保险）
html = re.sub(r"const LICENSE_PUB = '[^']*';", "const LICENSE_PUB = '';", html, count=1)


# 3) 标题加「试用版」后缀，已经带过就不重复加
def _tag(m):
    t = m.group(1)
    return m.group(0) if '试用版' in t else '<title>%s · 试用版</title>' % t


html = re.sub(r'<title>(.*?)</title>', _tag, html, count=1, flags=re.S)

open(a.out, 'w', encoding='utf-8').write(html)
print(a.out, len(html))
