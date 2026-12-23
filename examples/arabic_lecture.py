#!/usr/bin/env python3
"""Arabic lecture text: same engine, same citations, same refusal rule.

Tokenization is Unicode-aware, so Arabic lectures can be indexed and queried
without any extra dependency. Answers are still sentences lifted from the
lecture itself, with the source file and heading cited.

Run from the repository root:
    python3 examples/arabic_lecture.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from lecture_qa import LectureQA

LECTURE = """# التعلم العميق

التعلم العميق يستخدم الشبكات العصبية متعددة الطبقات لتعلم التمثيلات من
البيانات مباشرة. التدريب يعدل الأوزان تدريجيا لتقليل دالة الخسارة باستخدام
الانحدار التدريجي.

# فرط التخصيص

فرط التخصيص يحدث عندما يحفظ النموذج بيانات التدريب بدلا من تعلم الأنماط
العامة. التنظيم يقلل فرط التخصيص عن طريق معاقبة الأوزان الكبيرة.
"""


def main():
    qa = LectureQA()
    n = qa.ingest_text(LECTURE, source="deep_learning_ar.txt")
    print(f"Indexed {n} chunk(s) from deep_learning_ar.txt.\n")

    for question in [
        "ما هو التعلم العميق؟",
        "كيف يقلل التنظيم فرط التخصيص؟",
        "ما هي عاصمة فرنسا؟",  # not in the lecture -> refusal
    ]:
        answer = qa.ask(question)
        print(f"Q: {question}")
        print(answer.render())
        print(f"(confident={answer.confident}, "
              f"citations={len(answer.citations)})\n")


if __name__ == "__main__":
    main()
