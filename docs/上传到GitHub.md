# 把「粤芽推测」发到 GitHub：完整流程

仓库已经建好：**https://github.com/JohnTsang848/xunwo**（public）。

代码类文件（HTML/Java/Swift/脚本）都能用 API 直接推上去；**安装包和截图是二进制**，只能走网页端拖拽或命令行 `gh` 上传。所以下面把流程拆成「一次性配置 → 推代码 → 传安装包 → 发 Release → 以后怎么更新」。

---

## 0. 一次性准备（只做一次）

```bash
# macOS 装 gh（Homebrew）
brew install gh
# 或 Linux：见 https://github.com/cli/cli#installation

gh auth login          # 选 GitHub.com → HTTPS → 浏览器登录
gh auth status         # 看到 Logged in to github.com as JohnTsang848 即可
```

> 本机没有 `gh` 时，以下所有命令都可以在 GitHub 网页端点按钮完成，文件对应关系见每步的「网页端做法」。

---

## 1. 把仓库拉到本地

```bash
gh repo clone JohnTsang848/xunwo
cd xunwo
```

**网页端做法**：仓库页 → `Code` → `Download ZIP`，解压后在里面操作。

---

## 2. 推代码（纯文本，可直接走 API / git push）

仓库里应该有这些文件：

```
粤芽推测-试用版.html               试用版（仓库唯一可运行的文件；完整版 index.html 不入库）
README.md  LICENSE  .gitignore
android/AndroidManifest.xml
android/src/com/yueya/app/MainActivity.java
android/res/values/{strings,colors,styles}.xml
android/res/mipmap-anydpi-v26/ic_launcher.xml
android/build-apk.sh
tools/make-icons.py
docs/上传到GitHub.md
```

首次提交：

```bash
git add .
git commit -m "feat: 粤芽推测 v1.0.0 —— 单文件命理与人格测试工具"
git branch -M main
git push -u origin main
```

**网页端做法**：仓库页 → `Add file` → `Upload files` → 把上面这些文件（保留目录结构，直接把文件夹拖进去）拖进窗口 → `Commit changes`。

---

## 3. 传二进制（安装包、图标、截图）

以下 4 类文件仓库里没有，需要手动放进去一次：

| 本地文件 | 仓库路径 | 说明 |
| --- | --- | --- |
| `assets/icon-1024.png` | `assets/icon-1024.png` | 图标源图；`tools/make-icons.py` 靠它生成各平台图标 |
| 应用截图 | `docs/screenshots/home.png` 等 | README 里展示用，建议 1240px 宽、JPEG 压缩 |
| `粤芽推测-1.0.0-arm64.dmg` | **不进仓库**，见第 4 步 | 3.6 MB，放 Release 附件 |
| `粤芽推测-1.0.0.apk` | **不进仓库**，见第 4 步 | 0.9 MB，放 Release 附件 |

上传方式（网页端最省事）：仓库页 → `Add file` → `Upload files` → 拖 `assets/`、`docs/screenshots/` 两个文件夹 → `Commit changes`。

命令行等价做法：

```bash
mkdir -p assets docs/screenshots
cp ~/Desktop/icon-1024.png assets/
cp ~/Desktop/home.png docs/screenshots/
git add assets docs/screenshots && git commit -m "chore: 图标与截图" && git push
```

---

## 4. 发 Release（两个安装包挂这里）

```bash
git tag v1.0.0
git push origin v1.0.0

gh release create v1.0.0 \
  "粤芽推测-1.0.0-arm64.dmg" \
  "粤芽推测-1.0.0.apk" \
  --title "粤芽推测 1.0.0" \
  --notes "首个公开版本：八字、周易六十四卦、16 型人格、职业兴趣、IQ、EQ 六模块；每个测试 24 小时免费 2 次。"
```

**网页端做法**：仓库页 → 右侧 `Releases` → `Create a new release` → 选择标签 `v1.0.0`（没有就新建）→ 填标题与说明 → 把 dmg/apk 拖进 `Attach binaries` 框 → `Publish release`。

发完之后 `https://github.com/JohnTsang848/xunwo/releases` 就是对外下载页，README 里的下载链接已经指向它。

---

## 5. 在 README 里放截图（可选但建议）

`docs/screenshots/home.png` 传上去以后，README 顶部加：

```markdown
![粤芽推测 首页](docs/screenshots/home.png)
```

GitHub 会自动渲染仓库内的相对路径图片。

---

## 6. 以后更新版本的固定动作

改完 `index.html` 之后：

```bash
# 1) 版本号：改 android/AndroidManifest.xml 里
#    android:versionCode  +1（整数，必须递增）
#    android:versionName  "1.0.1"

# 2) 重新出 APK
cd android && VERSION=1.0.1 ./build-apk.sh && cd ..

# 3) macOS 出 dmg（在 Mac 上，见 macos/build-mac.sh）
#    ./build-mac.sh   → 粤芽推测-1.0.1-arm64.dmg

# 4) 提交 + 打 tag + 发新版
git add -A && git commit -m "release: v1.0.1" && git push
git tag v1.0.1 && git push origin v1.0.1
gh release create v1.0.1 "粤芽推测-1.0.1-arm64.dmg" "粤芽推测-1.0.1.apk" \
  --title "粤芽推测 1.0.1" --notes "更新说明……"
```

**注意**：

- APK 换了 keystore 就等于换了签名，老用户无法覆盖安装。`build-apk.sh` 首次会生成 `android/build/xunwo.jks`，**这个 keystore 要单独备份**（已在 `.gitignore`，绝不入库）。
- dmg 里的 app 是 ad-hoc 签名（`codesign -s -`），没做 Apple 公证，所以首次打开要右键 → 打开；想彻底消掉这个提示需要 99 美元/年的 Apple Developer 账号 + `notarytool` 公证，个人项目没必要。

---

## 附：仓库名、描述、话题

建议在仓库页右上 `About` 里补：

- Description：`粤芽推测 —— 一个 HTML 文件，六种认识自己的方式：八字 · 周易 · 16 型人格 · 职业兴趣 · IQ · EQ`
- Topics：`jungian` `riasec` `iching` `bazi` `webview` `single-file` `offline` `chinese` `personality-test`
