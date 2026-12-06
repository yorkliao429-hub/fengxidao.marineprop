# 风息岛｜航海导航 Android 影视道具 V1.2.0

这是现有「风息岛_航海路线_交互道具_V1.2.html」的 Capacitor Android 工程源码。适用于剧组实拍手机屏幕。地图、地点、船务通知和航线均为虚构道具数据，不能用于实际航海导航。

- 4000×4400 本地海图、17,642 个水深标注、扩展海域及防越界逻辑均来自原始 V1.2。
- 风息岛外海锚地 → 岛外避风港；13.3 NM；02:13；6.0 kn。保留缩放、拖动、图层、船务消息、避风港和航线保存等交互。
- 原生应用桌面名称：航海导航；包名：`com.fengxidao.marineprop`；版本：1.2.0，versionCode 10200（按 `major*10000+minor*100+patch` 计算）。
- 无服务器、无 CDN、无远程图片/字体、无定位插件；资源全部放在 `www/`。原生 Manifest 删除 INTERNET 和 ACCESS_NETWORK_STATE，不添加定位、相机、录音和外部存储权限。
- 原生界面保留系统状态栏及导航栏，由 Capacitor 处理系统窗口边距；在应用前台保持屏幕常亮，便于拍摄。它是独立桌面应用，不是浏览器快捷方式。

## 1. 交付状态与适用范围

本包交付完整 Web 源码、原生覆盖源码、Android 工程生成脚本、GitHub Actions 构建配置和测试工具。`android/` 是根据固定版本官方模板生成的目录（不提交到仓库），因此这里没有预生成的 Gradle wrapper 二进制，也没有 `node_modules/`、构建产物或签名私钥。

当前制作环境无法访问 npm 仓库且未安装 Android SDK，因此未实际执行 `cap add/sync android`、Gradle 编译或真机安装；**这不是已编译 APK**。首次联网构建时自动生成真实 `package-lock.json`，并随 APK 上传，之后将 lock 提交到 GitHub 即使用 `npm ci` 锁定传递依赖。首次没有 lock 时，传递依赖仍可能随 npm 仓库变化；Debug APK 也不保证逐字节相同。详见 `docs/测试报告.md`。

## 2. 最快方式：用 GitHub Actions 生成 APK（推荐）

不需要在手机或本地电脑安装 Android Studio。GitHub 云端首次构建需要访问 npm、Google Maven、Maven Central、Android SDK 和 Gradle 下载服务；安装后的应用不需要网络。

1. 解压源码 ZIP。创建一个新的 GitHub 仓库，例如 `fengxidao-android`，建议私有仓库保护剧组素材。
2. 把解压后的 `fengxidao-android` 文件夹里的**所有内容**提交到仓库根目录。必须包含隐藏目录 `.github/workflows/`、`.gitignore`、`.gitattributes`。不要再套一层项目目录，不要只上传 ZIP。
3. 打开仓库的 **Actions** → **Android Debug APK**。若 Actions 被禁用，先在 Settings → Actions → General 允许所需 Actions。首次 push 会触发；也可以点击 **Run workflow** 手动触发。
4. 等对应的工作流运行成功（绿色勾）。打开该次运行，在页面底部 **Artifacts** 下载 `fengxidao-android-debug-<运行编号>`。
5. 解压 Artifacts ZIP，得到 `fengxidao-debug.apk`、`apk-verification.txt`、`SHA256SUMS.txt` 和 `package-lock.json`。把 APK 发送到 Android 手机安装。将生成的 `package-lock.json` 放回仓库根目录并提交，以后自动使用锁定依赖。

可在本地 Git 终端提交（把 `<YOUR-REPO>` 改成实际 GitHub 仓库地址）：

```bash
cd fengxidao-android
git init -b main
git add .
git commit -m "Initial offline navigation prop"
git remote add origin https://github.com/<YOUR-REPO>.git
git push -u origin main
```

如果仓库已有提交，先 clone 再复制项目内容，避免覆盖已有历史。网页上传时请确认 `.github/workflows/android-debug.yml` 真正存在于仓库根目录下。每次 push 都会触发编译，PR 也会触发；同一分支更新会取消前一个正在运行的构建。Artifacts 保留 30 天，可自行调整。

## 3. 项目结构（可维护的源代码）

```text
fengxidao-android/
├── .github/workflows/android-debug.yml  # 云端编译、APK 验证及上传
├── .gitignore                          # 忽略生成目录，不忽略 native/android
├── .gitattributes
├── .nvmrc                              # Node 22.16.0
├── package.json                        # 固定 Capacitor 7.4.4
├── capacitor.config.json               # 本地 WebView、无远程 URL
├── www/
│   ├── index.html                      # 页面结构、CSP
│   ├── styles.css                      # 响应式 CSS 与安全区
│   ├── chart-data.js                   # 虚构坐标、水深、航线数据
│   ├── app.js                          # Canvas、手势、按钮、状态、保存
│   ├── assets/chart.webp               # 4000×4400 原始扩展海图
│   └── unsupported.html/css            # 不兼容 WebView 的本地错误提示
├── native/android/app/src/main/        # 原生覆盖源码（必须提交）
│   ├── AndroidManifest.xml             # 启动入口、权限策略
│   ├── java/.../MainActivity.java      # 返回键、屏幕常亮、字号稳定
│   └── res/drawable/fx_launcher.xml    # 本地应用图标
├── scripts/
│   ├── check-web.mjs                   # 静态完整性、语法、航线逻辑校验
│   ├── preview.mjs                     # 仅本地开发预览，无需依赖包
│   ├── prepare-android.mjs             # cap add/sync、原生覆盖、文件校验
│   ├── build-android.mjs               # Gradle Debug APK 编译及复制
│   └── verify-apk.py                   # APK 文件/权限/签名/资源哈希验证
├── tests/offline_browser.py             # 可重复运行的前端触控回归
└── docs/                               # 构建、测试说明与原始素材信息
```

生成后 `android/app/src/main/assets/public/` 对应 `www/`，`android/app/src/main/assets/capacitor.config.json` 对应 Capacitor 配置。`scripts/prepare-android.mjs` 会逐文件比较源资源和 Android 资源，避免漏打包或使用过期素材。

## 4. 本地开发预览（不需要 npm install）

安装 Node.js 22.16.0，在项目根目录执行：

```bash
npm run check
npm run preview
```

电脑浏览器打开 `http://127.0.0.1:4173/`。预览服务器只监听本机回环地址，不属于 Android 运行时；不能将该地址写入 `capacitor.config.json` 的 `server.url`。要停止预览按 Ctrl+C。原生运行时直接从 APK 内部读取文件。

## 5. 本地 Android 编译

建议使用 Node.js 22.16.0 / npm 10.9.2、JDK 21、Android SDK Platform 35、Build Tools 35.0.0、Platform Tools、Android SDK Command-line Tools。Android Studio 使用 JDK 21。Capacitor 7.4.4 官方模板自带 Gradle Wrapper 与 Android Gradle Plugin 配置；不要另装不匹配的全局 Gradle 或手改 wrapper。最低 Android API 23（Android 6.0）；本项目要求现代 WebView（普通 Android WebView 配置门槛 90），低版本系统未必可以更新至合适的 WebView。实际建议 Android 10+、已更新系统 WebView 的手机。无法保证所有厂商、所有型号兼容。

首次联网安装：

```bash
node -v
npm -v
java -version
npm install --package-lock-only --ignore-scripts --no-audit --no-fund
npm ci
npm run check
npm run android:prepare
```

如果已有仓库里的 lock，直接 `npm ci`，不要重复生成 lock。`android:prepare` 首次执行官方 `cap add android`，每次执行 `cap sync android` 并覆盖 `native/android` 中的源码；设置应用版本号、校验 SDK 版本和全部资源路径。若中途失败导致不完整的 `android/` 目录，先备份任何手工改动，删除生成目录后重新执行。

SDK 环境变量：

```bash
# macOS 示例（Linux 请改为本机真实 SDK 路径）
export ANDROID_HOME="$HOME/Library/Android/sdk"
export PATH="$ANDROID_HOME/platform-tools:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"
sdkmanager --licenses
sdkmanager 'platforms;android-35' 'build-tools;35.0.0' 'platform-tools'
```

Windows PowerShell 示例：

```powershell
$env:ANDROID_HOME = "$env:LOCALAPPDATA\Android\Sdk"
$env:Path += ";$env:ANDROID_HOME\platform-tools;$env:ANDROID_HOME\cmdline-tools\latest\bin"
sdkmanager.bat --licenses
sdkmanager.bat 'platforms;android-35' 'build-tools;35.0.0' 'platform-tools'
```

使用本机实际路径；如果 Android Studio 安装了 SDK 但没有命令行工具，在 SDK Manager 中安装后再运行。JDK 21 的 `JAVA_HOME` 也需指向实际安装目录。

编译：

```bash
npm run android:debug
python3 scripts/verify-apk.py dist/fengxidao-debug.apk
```

Windows 可用 `py -3 scripts/verify-apk.py dist/fengxidao-debug.apk`。生成文件 `dist/fengxidao-debug.apk`；原始 Gradle 产物 `android/app/build/outputs/apk/debug/app-debug.apk`。脚本用系统自带 Gradle Wrapper 进行 `:app:assembleDebug`，无需自行安装 Gradle。Python 仅用于 APK 校验。Windows 上如 SDK 位于带空格的路径，优先用 Android Studio 的 SDK Manager；若 apksigner 的 BAT 命令引号报错，请在 PowerShell 中直接执行 `& "$env:ANDROID_HOME\build-tools\35.0.0\apksigner.bat" verify --verbose --print-certs dist/fengxidao-debug.apk`。

也可以执行 `npm run android:open` 打开 Android Studio → Build → Build APK(s)。不要使用 `--live-reload`、`-l --external` 或远程 URL，否则与完全离线的拍摄要求相冲突。

## 6. 安装及更新

**手机直接安装：** 下载 Artifact 并解压，将 `fengxidao-debug.apk` 传到 Android 手机；从文件管理器点开，按系统提示允许该来源安装应用。安装后桌面出现「航海导航」图标。不要在 iPhone 安装 APK；该工程只面向 Android。

**ADB 安装（电脑 + USB 数据线）：** 手机启用开发者选项/USB 调试，信任本机后：

```bash
adb devices
adb install -r dist/fengxidao-debug.apk
adb shell am start -n com.fengxidao.marineprop/.MainActivity
```

**重要：连续版本覆盖安装与签名。** GitHub 托管 runner 每次可能生成不同的默认 Debug keystore；如果没有配置固定调试签名，新的 APK 可能不能覆盖上一次安装（`INSTALL_FAILED_UPDATE_INCOMPATIBLE`）。可卸载旧应用再安装（会清除应用数据），或提前配置同一个仅供调试的签名密钥。推荐后者用于剧组多次更新。

仅生成项目专用的 Debug keystore，不要使用生产/商店发布签名：

```bash
keytool -genkeypair -v -keystore fx-debug.keystore -storetype JKS \
  -storepass android -alias androiddebugkey -keypass android \
  -keyalg RSA -keysize 2048 -validity 10000 \
  -dname 'CN=Android Debug,O=Fengxidao Prop,C=CN'
```

GitHub 仓库 → Settings → Secrets and variables → Actions → New repository secret，名称 `DEBUG_KEYSTORE_B64`，值为该文件的 Base64（不换行）。macOS/Linux 可用 `base64 < fx-debug.keystore | tr -d '\n'`；Windows PowerShell 可用 `[Convert]::ToBase64String([IO.File]::ReadAllBytes((Resolve-Path 'fx-debug.keystore').Path))`。不要将 keystore 或 Base64 提交仓库、公开分享或用于发布版。工作流会恢复到 `$HOME/.android/debug.keystore`；由同一密钥签名的后续版本可以在相同包名下覆盖安装。若第一版已经用随机密钥签名，改用固定密钥后需先卸载一次旧应用。来自 fork 的 PR 不会得到该 Secret。

## 7. 离线与权限验证

- Capacitor 使用 `https://localhost` 虚拟本地 origin，由原生 WebView 资产拦截提供 `assets/public/`，不是访问公网、局域网或启动网站服务器。无 `server.url`，无外部导航白名单，无明文网络。
- `index.html` CSP 明确限制 `connect-src 'none'`、本地图片与字体；允许 Capacitor 注入的本地 bridge 脚本。没有远程资源或地理定位 API。字体使用系统已有字体栈。
- Manifest 使用 `tools:node="remove"` 移除 INTERNET 和 ACCESS_NETWORK_STATE；最终合并后的 APK 权限需通过 `verify-apk.py`，而不是只看源 Manifest。AndroidX 可能生成应用私有的签名级权限，不属于网络或敏感权限。
- 航线保存使用 WebView 本地存储；退出应用不会主动删除它，卸载或清除数据会删除。不会读取用户实际位置、账户或联系人。
- 运行时零外部依赖与编译时下载依赖是两件事。首次 CI/Gradle 编译仍需网络。

安装后验收：先打开飞行模式，并关闭 Wi-Fi、移动数据、VPN；最好在首次安装后、首次启动前就断网。打开桌面图标，确保首页海图正常出现。依次执行下一节的测试。重新启动应用、切换方向、放大缩小；不要把只在有网时正常运行当作离线验收通过。

## 8. 真机测试清单（需在实际 APK 构建后执行）

- [ ] 飞行模式冷启动：画面完整，地图和航线可见；无白屏、网页加载失败、联网请求提示。
- [ ] 起终点：风息岛外海锚地 → 避风港；13.3 NM / 02:13 / 6.0 kn；不得出现风南码头等新名称。
- [ ] 单指拖动、双指缩放、缩放按钮：拖到四周边界、最大缩小、最大放大均无露底色或超范围。
- [ ] 避风港、锚地、航线总览、一键恢复、图层开关正常。
- [ ] 船务公司通知与地图切换正常，Android 系统返回键先关闭弹层，再返回通知，再退出。
- [ ] 模拟导航不请求 GPS；航线保存后退出、重新打开可恢复保存状态。
- [ ] 手机横竖屏、小屏、大屏、挖孔/刘海、手势导航和三键导航下按钮与文字不裁切。
- [ ] 屏幕保持常亮；退出到后台后不继续强制常亮；长时间拍摄检查温度和耗电。
- [ ] 调试签名相同的两个版本可以覆盖更新，用户数据保留。
- [ ] 在剧组实际手机（如华为、小米、OPPO、vivo、三星）上分别测试；实际摄像机拍摄检查曝光、频闪、刷新率和摩尔纹。

调试命令（USB 调试开启）：

```bash
adb shell dumpsys package com.fengxidao.marineprop
adb shell dumpsys webviewupdate
adb logcat -d -s Capacitor AndroidRuntime chromium
adb exec-out screencap -p > screen.png
```

若出现空白：首先看 CI APK 校验是否成功，再检查 Android System WebView 是否更新、系统权限、资源是否完整及 logcat；不要随意将 `server.url` 改成网站地址或添加不必要的权限。旧 WebView 可显示本地 unsupported 页面，但厂商差异仍需真机确认。

## 9. 后续修改与持续编译

- 界面布局、色彩、字号：`www/styles.css`。
- 页面按钮、文本和消息：`www/index.html`；交互逻辑及动态参数：`www/app.js`。
- 地图、比例尺、航路点和水深：`www/chart-data.js` 和 `www/assets/chart.webp`。底图与数据须同坐标系，且航程/航时要与界面一致。当前静态检查会锁定本剧本的 13.3 NM、6.0 kn、133 分钟；如剧本确实要改，务必同步改数据、界面及 `scripts/check-web.mjs` 中的验收值。
- 原生启动、返回键、图标、权限：`native/android/`。不要只改被 Git 忽略的 `android/`；该目录会被同步或重新生成。
- 版本升级：更新 `package.json` 中 `version`（如 1.2.1），同步更新 lock 的根版本（可用 `npm install --package-lock-only`）；如改 Capacitor 版本，必须一起更新三项依赖、SDK、JDK、构建及校验脚本，重新做原生测试。本包故意固定 7.4.4，未采用浮动 latest。

```bash
npm run check
git add .
git commit -m "Update navigation prop"
git push
```

每次提交都会触发 GitHub Actions 新构建，无需再手工编辑 Android 工程。项目的 Debug APK 仅用于剧组内测/拍摄，发布到应用商店需要另行设计 release 签名、隐私声明及上架流程。

## 10. 额外前端触控回归

在 Python 3 环境执行 `python -m pip install playwright`，再执行 `python -m playwright install chromium`，然后 `python tests/offline_browser.py`。脚本使用 offline 浏览器上下文，将 `https://localhost` 请求通过测试路由直接从磁盘提供，并拒绝外部资源；不需要本地网站服务器。可选 `CHROMIUM_EXECUTABLE` 指向系统 Chromium。若环境的管理员策略阻止任何导航，可设置 `FX_TEST_INLINE=1` 运行内联素材回归（仅证明 Web 交互，不测试 URL 加载和存储持久化）。报告保存在 `reports/browser/`，结果以测试实际输出为准。此回归不能替代 Android 原生运行和安装验收。

参考官方文档：[Capacitor 7 Android](https://capacitorjs.com/docs/v7/android)、[Capacitor 7 配置](https://capacitorjs.com/docs/v7/config)、[迁移至 Capacitor 7](https://capacitorjs.com/docs/v7/updating/7-0)、[官方 7.4.4 源码](https://github.com/ionic-team/capacitor/tree/7.4.4)、[GitHub Actions Artifacts](https://docs.github.com/en/actions/using-workflows/storing-workflow-data-as-artifacts)。
