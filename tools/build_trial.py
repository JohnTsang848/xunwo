"""从完整版生成阉割试用版：只改构建开关，其余代码同源。"""
import re

SRC = '八字测算.html'
DST = '寻我-试用版.html'

html = open(SRC, encoding='utf-8').read()
assert "const BUILD_MODE = 'full';" in html
html = html.replace("const BUILD_MODE = 'full';", "const BUILD_MODE = 'trial';", 1)
# 试用版不内嵌授权公钥（入口本来就隐藏，双保险）
html = re.sub(r"const LICENSE_PUB = '[^']*';", "const LICENSE_PUB = '';", html, count=1)
html = html.replace('<title>寻我 · 命理与自我认知</title>', '<title>寻我 · 试用版</title>', 1)
open(DST, 'w', encoding='utf-8').write(html)
print(DST, len(html))
