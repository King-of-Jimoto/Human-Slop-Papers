"""XLNet: count tasks with a BERT comparison in Tables 2-5."""
tables = {"Table2": ["RACE", "ClueWeb09-B"],
          "Table3": ["SQuAD1.1", "SQuAD2.0"],
          "Table4": ["IMDB", "Yelp-2", "Yelp-5", "DBpedia", "Amazon-2", "Amazon-5"],
          "Table5": ["MNLI", "QNLI", "QQP", "RTE", "SST-2", "MRPC", "CoLA", "STS-B"]}
total = 0
for name, tasks in tables.items():
    total += len(tasks)
    print(f"{name} comparable={len(tasks)}")
print(f"total comparable={total} claimed=20 controlled(Table1)=11")
assert total == 18
print("20 tasks is not reproduced: 18 with BERT comparison, 11 under comparable settings")
