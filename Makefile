ANTLR_JAR ?= antlr-4.13.2-complete.jar
GRAMMAR    = cantor.g4

.PHONY: all clean check-antlr

all: check-antlr
	java -jar $(ANTLR_JAR) -Dlanguage=Python3 -visitor -no-listener $(GRAMMAR)

check-antlr:
	@test -f "$(ANTLR_JAR)" || \
	  (echo "ERROR: ANTLR jar not found: $(ANTLR_JAR)" >&2; \
	   echo "Put antlr-4.13.2-complete.jar here or run: make ANTLR_JAR=/path/to/jar" >&2; \
	   exit 1)

clean:
	rm -f cantorLexer.py cantorParser.py cantorVisitor.py \
	      cantor.tokens cantor.interp \
	      cantorLexer.tokens cantorLexer.interp
	rm -rf __pycache__
