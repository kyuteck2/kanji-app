# WindowsでPythonからAndroid APKを作る手順を教えて

Windows PC上で、Python + Kivyを使ってAndroidアプリ（APK）を作りたいです。

以下の環境・方針で、初心者でも迷わないように**実際にコピペできるコマンド中心**で手順を説明してください。

## 前提環境

* Windows 11
* WSL2を使用
* Ubuntu 26.04 LTS
* Python 3.12
* miseをWindows側のPython環境管理に使用
* GUIはKivy
* Androidの読み上げはAndroid標準TextToSpeechを使用
* APK作成にはBuildozer + python-for-androidを使用
* Android端末へAPKを直接インストールする
* Google Playへの公開は今回は行わない

## やりたいこと

Windows側では、

```text
project/
├─ main.py
├─ kanji_data.py
├─ NotoSansJP-Regular.otf
├─ mise.toml
└─ README.txt
```

のようなプロジェクトを作り、

```powershell
mise run setup
mise run run
```

でWindows上のKivyアプリを実行できるようにしたいです。

その後、WSL2のUbuntuからBuildozerを使って、

```bash
buildozer -v android debug
```

でAPKを作成したいです。

最終的には、

```text
project/
└─ bin/
   └─ xxxx.apk
```

のAPKをWindowsへコピーしてAndroid端末へインストールします。

## 特に説明してほしいこと

### 1. Windows側の準備

* miseの確認
* Python 3.12の準備
* Kivyのインストール
* mise.tomlの作成
* `mise run setup`
* `mise run run`

まで具体的に説明してください。

### 2. WSL2

Ubuntu 26.04 LTSを使用します。

```powershell
wsl --install -d Ubuntu-26.04
```

から始めて、

* Ubuntu初回設定
* sudoパスワード
* 必要なaptパッケージ
* Buildozer用Python仮想環境
* Buildozerのインストール

まで説明してください。

### 3. Buildozer

Ubuntu 26.04ではPython 3.14が標準になることを考慮してください。

`buildozer.spec`について、

```ini
requirements = python3,kivy,pyjnius
android.api = 36
android.minapi = 24
android.ndk = 28c
p4a.branch = develop
```

を使用する構成を前提にしてください。

ただし、これらのバージョンや設定が現在も適切かどうか、必要なら公式ドキュメントを確認してから説明してください。

### 4. Android TTS

Windowsでは必要に応じてgTTSなどを使用し、AndroidではAndroid標準TextToSpeechを使用する構成にしてください。

Android版では不要なライブラリをrequirementsに入れないようにしてください。

### 5. 日本語フォント

`NotoSansJP-Regular.otf`をプロジェクトに置き、

```python
LabelBase.register(
    name="JP",
    fn_regular=FONT_PATH
)
```

でKivyから読み込む方法を説明してください。

また、Android APKにOTFを確実に同梱するための`buildozer.spec`設定も説明してください。

### 6. APK作成

以下まで説明してください。

```bash
buildozer -v android debug
```

初回ビルドで時間がかかること、
生成されたAPKの場所、
Windowsへコピーする方法、
ADBを使ったAndroidへのインストール方法。

### 7. よくあるエラー

特に以下のようなエラーについて原因と対処方法を説明してください。

```text
charset_normalizer-...android...whl is not a supported wheel
```

この場合、古いpython-for-androidがキャッシュされている可能性を確認し、

```bash
rm -rf .buildozer/android/platform/python-for-android
```

など、必要なキャッシュ削除・再ビルド方法を説明してください。

### 8. 署名

最後に、

* debug APK
* release APK
* keystore
* alias
* keystore password

の違いを簡潔に説明してください。

GitHub Releasesなどで直接APKを配布する場合に必要なものも説明してください。

## 回答形式

初心者向けにしてください。

各手順について、

1. 「どこで実行するか」（Windows PowerShell / Ubuntu）
2. コピペするコマンド
3. 正常なら何が表示されるか
4. エラーになった場合の確認方法

を明記してください。

特に、存在しないコマンドや古い情報を推測で書かないでください。

2026年現在の情報が必要な部分は、可能ならKivy、Buildozer、python-for-android、Microsoft WSLの公式ドキュメントを確認してから回答してください。
