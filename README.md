# Python RAG System

LlamaIndex + Ollama + Chromaを使用したRetrieval-Augmented Generation (RAG) システムです。ローカルのMarkdownドキュメントをベクトル化し、LLMを活用した質問応答を実現します。

## 📋 プロジェクト概要

このプロジェクトは、以下の機能を提供します：

- **ドキュメント管理**: `documents/` ディレクトリ内のMarkdownファイルを自動読み込み
- **ベクトル化**: Ollama Embeddingモデルでドキュメントをベクトル化
- **ベクトルDB**: Chromaを使用したベクトルデータベースで管理
- **LLM応答**: Ollama gemma4モデルを使用した質問応答
- **RAG検索**: 関連度の高い文書を検索して回答に利用

## 📁 ディレクトリ構成

```
python_rag/
├── README.md                 # このファイル
├── requirements.txt          # Python依存パッケージ一覧
├── main.py                   # メインプログラム（RAGシステム）
├── documents_splitter.py     # ドキュメント分割ユーティリティ
├── documents/               # ドキュメント格納ディレクトリ（Markdownファイル）
├── chroma_db/               # Chromaベクトルデータベース（自動生成）
└── .vscode/                 # VS Code設定
```

### 各ファイルの説明

| ファイル | 説明 |
|---------|------|
| `main.py` | RAGシステムのメインスクリプト。ドキュメント登録、インデックス作成、質問処理を実装 |
| `documents_splitter.py` | Markdownファイルを句点（。）で分割し、チャンク化するユーティリティ |
| `documents/` | 質問に応答するためのMarkdownドキュメント格納ディレクトリ |
| `chroma_db/` | Chromaが生成するベクトルデータベースディレクトリ（`python main.py -a` で自動作成） |
| `requirements.txt` | pip install に必要な150以上のパッケージリスト |

## 🚀 セットアップ・実行方法

### 前提条件

- Python 3.8以上
- Ollama（ローカルLLMサーバー）が `http://localhost:11434` で起動していること

### 1. 環境セットアップ

```bash
# リポジトリをクローン
cd python_rag

# Pythonパッケージのインストール
pip install -r requirements.txt
```

### 2. Ollama の準備

```bash
# Ollama を起動（別ターミナル）
ollama serve

# 必要なモデルをダウンロード（初回のみ）
ollama pull gemma4:e4b-mlx
ollama pull qwen3-embedding:latest
```

確認：`http://localhost:11434/api/tags` にアクセスしてモデルが表示されることを確認

### 3. ドキュメントの配置

`documents/` ディレクトリにMarkdownファイル（`.md`）を配置します。

**例:**
```
documents/
├── guide.md
├── api_doc.md
└── tutorial.md
```

### 4. インデックスの作成と実行

#### 4a. ドキュメントをDBに登録（インデックス作成）

```bash
python main.py -a
```

**出力例:**
```
ドキュメントを読み込んでDBに登録します
add
インデキシングが完了しました。

【ベクトル値（最初の1件）】
次元数: 384
ベクトル値（先頭20次元）: [0.123, -0.456, ...]
ベクトル値全体: [...]
```

- ドキュメントが句点（。）でチャンク化されます
- 各チャンクがベクトル化され、Chromaに保存されます
- 処理時間が秒単位で表示されます

#### 4b. 質問を実行

```bash
python main.py -q "質問内容"
```

**例:**
```bash
python main.py -q "このプロジェクトの目的は何ですか？"
```

**出力例:**
```
質問を受け付けました: このプロジェクトの目的は何ですか？
query
LLMの応答: 
このプロジェクトはRetrieval-Augmented Generation（RAG）...

【参照文書】
1. guide.md
   スコア: 0.8234

2. tutorial.md
   スコア: 0.7891
```

#### 4c. データベースをクリア

```bash
python main.py -d
```

- `chroma_db/` ディレクトリが削除されます
- 次回の `-a` で新規インデックスが作成されます

## 📚 主要なパッケージ

| パッケージ | 用途 |
|----------|------|
| `llama-index-core` | RAGフレームワーク（ドキュメント読み込み、インデックス） |
| `llama-index-embeddings-ollama` | Ollamaを使用したEmbedding生成 |
| `llama-index-llms-ollama` | OllamaのLLM統合 |
| `chromadb` | ベクトルデータベース |
| `llama-index-vector-stores-chroma` | LlamaIndexとChromaの統合 |

## ⚙️ 設定項目（main.py）

```python
# LLMモデル設定
Settings.llm = Ollama(
    model="gemma4:e4b-mlx",           # 使用するLLMモデル
    request_timeout=120,               # タイムアウト（秒）
    base_url="http://localhost:11434"  # OllamaサーバーURL
)

# Embeddingモデル設定
Settings.embed_model = OllamaEmbedding(
    model_name="qwen3-embedding:latest",  # 使用するEmbeddingモデル
    base_url="http://localhost:11434"
)

# チャンク分割設定
Settings.text_splitter = SentenceSplitter(
    include_metadata=True,
    chunk_size=500,           # チャンクサイズ（文字数）
    chunk_overlap=25,         # チャンク間の重複
    paragraph_separator="。"  # 句点で分割
)

# クエリ設定
query_engine = index.as_query_engine(
    similarity_top_k=5,       # 検索結果の上位5件を参照
    response_mode="compact"   # 回答の圧縮モード
)
```

## 🔧 トラブルシューティング

| 症状 | 原因 | 解決方法 |
|-----|------|--------|
| `Connection refused` | Ollama サーバーが起動していない | `ollama serve` を実行 |
| `No such file or directory: documents` | documents/ ディレクトリがない | `mkdir documents` で作成 |
| `関連するコレクションが見つかりません` | インデックスが作成されていない | `python main.py -a` を実行 |
| タイムアウトエラー | LLM処理が遅い | `request_timeout` を増やす |
| Embeddingモデルが見つからない | Ollamaにモデルがない | `ollama pull qwen3-embedding:latest` を実行 |

## 📖 使用例

### 例1: ドキュメント登録と質問

```bash
# 1. ドキュメント登録
python main.py -a

# 2. 質問実行
python main.py -q "Pythonの使い方を教えてください"

# 3. 別の質問
python main.py -q "このシステムの特徴は何ですか？"
```

### 例2: ドキュメント更新

```bash
# 1. documents/ に新しいMarkdownを追加
# 2. インデックスをクリア
python main.py -d

# 3. 新しいインデックスを作成
python main.py -a

# 4. 新しいドキュメントで質問
python main.py -q "新しい内容について教えてください"
```

## 💡 コマンドラインオプション

```
-a, --add          ドキュメント登録・インデックス作成
-d, --delete       データベースクリア
-q, --query TEXT   LLMへ質問文を実行
-h, --help         ヘルプを表示
```

**ヘルプを表示:**
```bash
python main.py -h
```

## 📊 処理フロー

```
┌─────────────────────┐
│ documents/ から     │
│ Markdownを読み込み  │
└──────────┬──────────┘
           │
           ↓
┌─────────────────────┐
│ 句点（。）で分割    │
│ (document_splitter) │
└──────────┬──────────┘
           │
           ↓
┌─────────────────────┐
│ Ollama Embedding    │
│ でベクトル化        │
└──────────┬──────────┘
           │
           ↓
┌─────────────────────┐
│ Chroma DBに保存     │
└──────────┬──────────┘
           │
     ┌─────┴──────┐
     │             │
     ↓             ↓
┌──────────┐  ┌──────────────┐
│ 質問入力 │  │ ベクトル検索 │
└──────────┘  │ (top_k=5)    │
     │        └──────┬───────┘
     │               │
     └──────┬────────┘
            ↓
    ┌──────────────────┐
    │ Ollama LLM       │
    │ (gemma4:e4b-mlx) │
    └──────┬───────────┘
           ↓
    ┌──────────────────┐
    │ 回答とスコア表示 │
    └──────────────────┘
```

## 📝 注意事項

- Ollamaのモデルは最初のダウンロード時に数GBのデータが必要です
- 大量のドキュメントの場合、インデックス作成に時間がかかります
- Chromaデータベースは `chroma_db/` に永続化されます
- `python main.py -d` で完全にクリアできます

## 🎯 活用例

- **ナレッジベース**: チーム内の知識をMarkdownで管理し、質問応答可能に
- **ドキュメント検索**: APIドキュメントやマニュアルの高速検索
- **学習支援**: 教材をMarkdownで管理し、AI講師として活用
- **FAQ システム**: よくある質問とドキュメントを統合

---

**最終更新**: 2026年5月27日
