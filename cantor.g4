grammar cantor;

program
    : statement* EOF
    ;

statement
    : mainDirective
    | extendedDirective
    | importDirective
    | functionDefinition
    ;

mainDirective
    : MAIN identifier
    ;

extendedDirective
    : EXTENDED
    ;

importDirective
    : IMPORT identifier
    ;

functionDefinition
    : DEFINE identifier documentation? expression
    ;

documentation
    : DOC
    ;

expression
    : pairExpression
    | compExpression
    | compairExpression
    | muExpression
    | primrecExpression
    ;

pairExpression
    : PAIR identifier identifier
    ;

compExpression
    : COMP identifier identifier
    ;

compairExpression
    : COMPAIR identifier identifier identifier
    ;

muExpression
    : MU identifier
    ;

primrecExpression
    : PRIMREC identifier identifier identifier
    ;

identifier
    : ID
    ;

MAIN
    : 'main'
    ;

EXTENDED
    : 'extended'
    ;

IMPORT
    : 'import'
    ;

DEFINE
    : 'define'
    ;

PAIR
    : 'pair'
    ;

COMP
    : 'comp'
    ;

COMPAIR
    : 'compair'
    ;

MU
    : 'mu'
    ;

PRIMREC
    : 'primrec'
    ;

DOC
    : '[' ~[\]]* ']'
    ;

ID
    : [a-zA-Z_][a-zA-Z_0-9]*
    ;

COMMENT
    : '#' ~[\r\n]* -> skip
    ;

WS
    : [ \t\r\n]+ -> skip
    ;

LEXICAL_ERROR
    : .
    ;
