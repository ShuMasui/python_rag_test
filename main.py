# 標準ライブラリ
import argparse
import shutil
import time


# LlamaIndex core
from llama_index.core import (
    SimpleDirectoryReader,
    VectorStoreIndex,
    Settings,
    StorageContext,
    PromptTemplate
)
from llama_index.core.node_parser import SentenceSplitter
from llama_index.core.postprocessor import LLMRerank


# その他
from llama_index.llms.ollama import Ollama
from llama_index.embeddings.ollama import OllamaEmbedding
from llama_index.vector_stores.chroma import ChromaVectorStore
import chromadb

# アノテーション
def measure(label):
    def _measure(func):
        def wrapper(*args):
            print (label)
            t1 = time.time() * 1000
            result = func(*args)
            t2 = time.time() * 1000
            print ("{:f} s".format((t2-t1)/1000))
            return result
        return wrapper
    return _measure


# モデル指定
Settings.llm = Ollama(model="gemma4:e4b-mlx ", request_timeout= 120, base_url="http://localhost:11434" )
Settings.embed_model = OllamaEmbedding(model_name="qwen3-embedding:latest", base_url="http://localhost:11434")


# Chroma のセットアップ
db = chromadb.PersistentClient(path="./chroma_db")
chroma_collection = db.get_or_create_collection("llamaindex")
vector_store = ChromaVectorStore(chroma_collection=chroma_collection)


# ローカルディレクトリの読み込み対象ファイルを読込み、インデキシング。
@measure("add")
def create_index():
    print("ドキュメントを読み込んでDBに登録します")


    # チャンクサイズ等の指定
    Settings.text_splitter = SentenceSplitter( include_metadata=True, chunk_size=500, chunk_overlap=25, paragraph_separator="。")

    
    # ドキュメント情報取得
    reader = SimpleDirectoryReader(input_dir="./documents", required_exts=[".md"])
    raw_docs = reader.load_data()


    # ストレージコンテキストを指定
    storage_context = StorageContext.from_defaults(vector_store=vector_store)


    # DBに登録
    VectorStoreIndex.from_documents(raw_docs, storage_context = storage_context )
    print("インデキシングが完了しました。")
    
    # 任意の1件のベクトル値を表示
    all_items = chroma_collection.get(include=["embeddings"])
    if all_items["embeddings"] is not None and len(all_items["embeddings"]) > 0:
        first_embedding = all_items["embeddings"][0]
        print("\n【ベクトル値（最初の1件）】")
        print(f"次元数: {len(first_embedding)}")
        print(f"ベクトル値（先頭20次元）: {first_embedding[:20]}")
        print(f"ベクトル値全体: {first_embedding}")


# DBのクリア
def delete_index():
    print("データベースをクリアします。")


    # 削除対象のデータ取得
    all_items = chroma_collection.get()
    ids = all_items["ids"]


    # 削除対象のデータがあれば削除、なければ何もしないルートへ。
    if ids:
        chroma_collection.delete(ids=ids)
        shutil.rmtree("./chroma_db")
        print("データベースのクリアが完了しました。")
    else:
        print("削除対象がありませんでした。")


# LLMに関する質問処理
@measure("query")
def query_llm( query_str: str):
    print(f"質問を受け付けました: {query_str}")

    
    # 情報の読み取り
    index = VectorStoreIndex.from_vector_store(vector_store)
    if chroma_collection.count() == 0:
        print("関連するコレクションが見つかりません。情報未登録の可能性があります。")
        return


    all_pmt = PromptTemplate( template='''\
    以下の文脈だけを踏まえて質問に回答してください。


    文脈: """
    {context_str}
    """


    質問: """
    {query_str}
    """
    ''')


    # Rerankerの初期化
    reranker = LLMRerank(
        choice_batch_size=5,
        top_n=3,
        llm=Settings.llm
    )


    # クエリエンジン初期化
    query_engine = index.as_query_engine(
        similarity_top_k=10,
        node_postprocessors=[reranker],
        text_qa_template=all_pmt,
        response_mode="compact"
    )


    # クエリの実行
    ai_msg = query_engine.query(query_str)
    print(f"LLMの応答: \n{ai_msg}")
    
    # ヒットした文書を列挙
    if hasattr(ai_msg, 'source_nodes') and ai_msg.source_nodes:
        print("\n【参照文書】")
        for i, node in enumerate(ai_msg.source_nodes, 1):
            print(f"\n{i}. {node.metadata.get('file_name', 'Unknown')}")
            print(f"   スコア: {node.score:.4f}")
    else:
        print("\n参照文書の情報が取得できませんでした。")


# コマンドライン引数の解析
def main():
    parser = argparse.ArgumentParser(description="llamaindexベースのRAGシステム")
    parser.add_argument("-a", "--add", action="store_true", help="ドキュメント登録・インデックス作成")
    parser.add_argument("-d", "--delete", action="store_true", help="データベースクリア")
    parser.add_argument("-q", "--query", type=str, help="LLMへ質問文を行う")
    args = parser.parse_args()


    if args.add:
        create_index()
    elif args.delete:
        delete_index()
    elif args.query:
        query_llm(args.query)
    else:
        print("いずれかのオプションを指定してください。-h オプションで使用方法を確認できます。")


if __name__ == "__main__":
    main()