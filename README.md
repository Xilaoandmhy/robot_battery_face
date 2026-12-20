# robot_battery_face

[![ROS 2 tests](https://github.com/Xilaoandmhy/robot_battery_face/actions/workflows/ros2-ci.yml/badge.svg?branch=main)](https://github.com/Xilaoandmhy/robot_battery_face/actions/workflows/ros2-ci.yml)

## 概要

このパッケージは、ROS 2のトピックからバッテリー残量を受け取り、残量に応じて仮想ロボットの表情と色を変化させ、端末に表示します。
また、バッテリー残量をパーセンテージとゲージで表示し、視覚的に確認できます。

## 実行例

![バッテリー残量が100%から0%まで5%ずつ減り、ロボットの表情と色が変わる様子](docs/battery_demo.gif)

## 動作環境

- Ubuntu 24.04 LTS
- ROS 2 Jazzy Jalisco
- Python 3.12

ロボット全体を表示するには、端末の大きさを横34列以上、縦13行以上にしてください。
これより小さい端末では、バッテリー残量などを1行で表示します。

## インストール方法

あらかじめ[ROS 2 Jazzy の公式手順](https://docs.ros.org/en/jazzy/Installation/Ubuntu-Install-Debs.html)に従って、ROS-Base または Desktop をインストールしてください。
以下のコマンドは Bash で実行します。先頭の `$` は入力不要です。

Git または `colcon` が未インストールの場合は、次のコマンドで両方をそろえます。

```console
$ sudo apt update
$ sudo apt install git python3-colcon-common-extensions
```

リポジトリを `~/ros2_ws/src` にクローンし、ワークスペースのルートでパッケージをビルドします。

```console
$ source /opt/ros/jazzy/setup.bash
$ mkdir -p ~/ros2_ws/src
$ cd ~/ros2_ws/src
$ git clone https://github.com/Xilaoandmhy/robot_battery_face.git
$ cd ~/ros2_ws
$ colcon build --packages-select robot_battery_face
$ source install/setup.bash
```

次のコマンドで `battery_face` が表示されれば、インストールは完了です。

```console
$ ros2 pkg executables robot_battery_face
robot_battery_face battery_face
```

新しい端末でこのパッケージを使うときは、次のコマンドでワークスペースの環境設定を読み込みます。

```console
$ source ~/ros2_ws/install/setup.bash
```

## 使用方法

端末を2つ開きます。実機がなくても、端末からバッテリー残量を送って動作を確認できます。

### 端末1でノードを起動する

```console
$ source ~/ros2_ws/install/setup.bash
$ ros2 run robot_battery_face battery_face
```

起動直後はメッセージを待ちます。最初の値を受信すると、ロボットが表示されます。

### 端末2からバッテリー残量を送る

まず、80%の残量を表す値 `80` を1回送信します。

```console
$ source ~/ros2_ws/install/setup.bash
$ ros2 topic pub --once /battery_percent std_msgs/msg/Int16 "{data: 80}"
```

端末1に緑色のロボットと「元気満々」が表示されます。次に、端末2で `data` を `10` に変えて送信します。

```console
$ ros2 topic pub --once /battery_percent std_msgs/msg/Int16 "{data: 10}"
```

端末1のロボットが赤色に変わり、「ご飯ちょうだい」と表示されます。
終了するには、端末1で `Ctrl+C` を押します。

## ノード・トピック

`battery_face` ノードは、バッテリー残量を受信するたびに、端末上のロボットの表情、色、残量ゲージを更新します。

| トピック名 | 通信方向 | メッセージ型 | `data` の内容 |
| --- | --- | --- | --- |
| `/battery_percent` | 購読（Subscribe） | `std_msgs/msg/Int16` | バッテリー残量（0〜100の整数、単位は `%`） |

範囲外の値を受信すると、ゲージが `?` に変わり、受信した値とともにエラーを表示します。例えば、`999` を送ると `ERR 999` と表示されます。
次に0〜100の値を受信すると、通常の表示に戻ります。

## バッテリー残量と表情

胸のゲージは20目盛りで、1目盛りが残量の5%に相当します。例えば、残量が10%のときは2目盛りが点灯します。

| バッテリー残量 | 表情 | 表示色 | セリフ |
| --- | --- | --- | --- |
| 80〜100% | `(^▽^)` | 🟢 緑 | 元気満々 |
| 50〜79% | `(0▽0)` | 🔵 シアン | 普通 |
| 20〜49% | `(-_-)` | 🟡 黄 | 疲れた |
| 1〜19% | `(T_T)` | 🔴 赤 | ご飯ちょうだい |
| 0% | `(X_X)` | 🔴 赤 | 死ぬ |
| 0%未満または100%を超える値 | `(?_?)` | 🟣 マゼンタ | なにこれ |

## テスト

単体テストでは、表情と色が切り替わる境界値、ゲージの目盛り数、範囲外の値に対する表示を確認します。

通信テストでは、`ros2 run` で `battery_face` ノードを起動し、テスト用のトピックに `10`、`999`、`80` の順で値を送信します。
端末の同じ位置で表示が「ご飯ちょうだい」→「なにこれ」→「元気満々」と切り替わることを確認します。

テストに必要なパッケージをインストールします。

```console
$ sudo apt update
$ sudo apt install python3-pytest ros-jazzy-ros2run ros-jazzy-ament-copyright ros-jazzy-ament-flake8 ros-jazzy-ament-pep257
```

「インストール方法」に従ってビルドした後、次のコマンドを実行します。

```console
$ cd ~/ros2_ws
$ source install/setup.bash
$ colcon test --packages-select robot_battery_face --return-code-on-test-failure
$ colcon test-result --test-result-base build/robot_battery_face --verbose
```

著作権表示とライセンス、コードの書式、docstring のチェックを含む全24件のテストに合格すると、次のように表示されます。

```text
Summary: 24 tests, 0 errors, 0 failures, 0 skipped
```

プッシュ時とプルリクエスト時のテスト結果は、[GitHub Actions](https://github.com/Xilaoandmhy/robot_battery_face/actions/workflows/ros2-ci.yml) で確認できます。

## ライセンス

Copyright 2026 Xilao

本パッケージは [Apache License 2.0](LICENSE)（`Apache-2.0`）のもとで配布しています。
ROS 2 のテンプレートに由来するコードの著作権表示は、各ファイルの冒頭に記載しています。

## 謝辞

- パッケージのひな形には、`ros2 pkg create` が生成する [ROS 2 Jazzy の `ament_python` テンプレート](https://github.com/ros2/ros2cli/tree/jazzy/ros2pkg/ros2pkg/resource/ament_python)を使用しました。`test_copyright.py`、`test_flake8.py`、`test_pep257.py` は Open Source Robotics Foundation, Inc. のテストをもとにしています。
- 実行例の GIF は、`battery_face` ノードの端末出力を [agg](https://github.com/asciinema/agg) で変換して作成しました。

### 生成AIの利用について

本パッケージの開発には、生成AI（ChatGPT、OpenAI Codex）を利用しました。

- 仮想ロボットの描画処理や色の変更はCodexの支援を受けて実装しました。
- テストコードのレビューおよび修正にCodexを利用しました。
- GitHub Actionsの設定ファイルの動作確認にCodexの支援を受けました。
- 著作権表示およびライセンスに関する確認と修正にCodexを利用しました。
- READMEの日本語翻訳（原文中国語）およびMarkdownの整形にCodexを利用しました。
