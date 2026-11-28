from actions.question_answer import answer_document_question

file_path = input("Enter the full path of a document: ")
question = input("Ask a question about the document: ")

result = answer_document_question(file_path, question)

print("\n===== DOCUMENT ANSWER =====")
print(result)