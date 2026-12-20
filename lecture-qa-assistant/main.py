#!/usr/bin/env python3
"""Lecture Q&A Assistant — original code by Ammar, using LangChain (MIT) optionally.

Examples:
  python3 main.py demo
  python3 main.py ask "What is gradient descent?" --file data/sample_lecture.txt
  python3 main.py ingest data/sample_lecture.txt --index index.json
  python3 main.py ask "What is overfitting?" --index index.json
  python3 main.py chat --file data/sample_lecture.txt
"""
import argparse, sys
from lecture_qa import LectureQA
from lecture_qa.index import TfidfIndex

DEMO_QS=["What is gradient descent and what does the learning rate control?",
         "How does regularization help with overfitting?",
         "What is the capital of France?"]  # last one must be refused: not in lectures

def build(args):
    qa=LectureQA()
    if getattr(args,"index",None):
        try: qa.index=TfidfIndex.load(args.index); return qa
        except FileNotFoundError: pass
    for f in (getattr(args,"file",None) or ["data/sample_lecture.txt"]): qa.ingest_file(f)
    return qa

def main(argv=None):
    p=argparse.ArgumentParser(description="Ask questions answered only from your lectures, with citations.")
    sub=p.add_subparsers(dest="cmd",required=True)
    for name in ("demo","chat"):
        s=sub.add_parser(name); s.add_argument("--file",action="append")
    s=sub.add_parser("ask"); s.add_argument("question"); s.add_argument("--file",action="append"); s.add_argument("--index")
    s=sub.add_parser("ingest"); s.add_argument("file",nargs="+"); s.add_argument("--index",default="index.json")
    args=p.parse_args(argv)
    if args.cmd=="ingest":
        qa=LectureQA(); n=sum(qa.ingest_file(f) for f in args.file)
        qa.index.save(args.index); print(f"Indexed {n} chunks -> {args.index}"); return 0
    qa=build(args)
    if args.cmd=="demo":
        for q in DEMO_QS: print(f"\nQ: {q}\n{qa.ask(q).render()}")
    elif args.cmd=="ask": print(qa.ask(args.question).render())
    else:
        print("Lecture Q&A — type a question, 'quit' to exit.")
        while True:
            try: q=input("\n> ").strip()
            except EOFError: break
            if q.lower() in ("quit","exit",""): break
            print(qa.ask(q).render())
    return 0
if __name__=="__main__": sys.exit(main())
