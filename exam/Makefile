MAIN = exam # Name of the pdf file without the .pdf extension
PDF  = $(MAIN).pdf

qp:
	python3 ../generate-qp.py $(PDF)

read-scanned:
	python3 ../read-scanned-answerbooks.py	

insert-missing:
	python3 ../insert-missing.py

fix-rotation:
	python3 ../fixrotation.py

.PHONY: qp read-scanned insert-missing fix-rotation
