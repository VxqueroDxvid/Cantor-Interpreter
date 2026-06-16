# Intèrpret del llenguatge Cantor

Intèrpret del llenguatge cantorià minimalista basat en funcions d'un sol paràmetre i les [funcions d'aparellament de Cantor](https://en.wikipedia.org/wiki/Pairing_function). Implementat amb Python i ANTLR4.

## Requisits

- Java (per executar ANTLR)
- Python 3.10+
- ANTLR runtime per Python:

```bash
python3 -m pip install antlr4-python3-runtime==4.13.2
```

## Compilació

```bash
make
```

Això genera els fitxers `cantorLexer.py`, `cantorParser.py` i `cantorVisitor.py` a partir de la gramàtica `cantor.g4`. El jar `antlr-4.13.2-complete.jar` ha d'estar al directori arrel del projecte.

## Execució

```bash
echo "3 2" | python3 cantor.py tests/add.cantor
```

L'entrada és una llista de naturals separats per espais. Es codifica com a parelles de Cantor de dreta a esquerra. La sortida és un únic natural.

## Estructura del projecte

| Fitxer | Descripció |
|---|---|
| `cantor.g4` | Gramàtica ANTLR del llenguatge |
| `cantor.py` | Punt d'entrada de l'intèrpret |
| `cantor_runtime.py` | Funcions predefinides i classes de runtime |
| `cantor_loader.py` | Parser i resolució d'imports |
| `cantor_ast_visitor.py` | Visitador de l'arbre de parse |
| `tests/` | Scripts cantorià + fitxers `.inp` i `.out` |

## Funcions predefinides

| Funció | Descripció |
|---|---|
| `id` | Identitat |
| `k_1` | Constant 1 |
| `add` | Suma: `<x.y>` → `x+y` |
| `mul` | Producte: `<x.y>` → `x*y` |
| `diff` | Diferència truncada: `<x.y>` → `max(0, x-y)` |
| `fst` | Primer element: `<x.y>` → `x` |
| `snd` | Segon element: `<x.y>` → `y` |

## Sintaxi

```
main nom_funcio
[extended]
[import nom_sense_extensio]*

define nom
    [documentacio]
    pair f g        # <f(x).g(x)>
    | comp f g      # f(g(x))
    | compair f g h # f(<g(x).h(x)>)
    | mu f          # minim k tal que f(<x.k>) != 0
    | primrec f g h # recursio primitiva
```

`compair` i `primrec` s'habiliten amb `extended`. Si s'importen d'un fitxer que ja declara `extended`, no cal repetir la directiva.

## Exemples

```bash
echo "3 2"    | python3 cantor.py tests/add.cantor        # 5
echo "3"      | python3 cantor.py tests/anterior.cantor   # 2
echo "6"      | python3 cantor.py tests/signe.cantor      # 1
echo "6 2 13" | python3 cantor.py tests/add3.cantor       # 21
echo "4"      | python3 cantor.py tests/factorial.cantor  # 24
echo "7 2"    | python3 cantor.py tests/div.cantor        # 3
echo "7 2"    | python3 cantor.py tests/mod.cantor        # 1
echo "4"      | python3 cantor.py tests/even.cantor       # 1
echo "7"      | python3 cantor.py tests/fibonacci.cantor  # 13
echo "3 5"    | python3 cantor.py tests/max_min.cantor    # 5
echo "3 5"    | python3 cantor.py tests/min.cantor        # 3
echo "3 5"    | python3 cantor.py tests/cond.cantor       # 5
```

## Decisions de disseny

**Codificació de l'entrada**: la llista d'entrada es codifica aparellant de dreta a esquerra. Una llista buida es codifica com a 0.

**Imports**: quan s'importa un fitxer, les seves directives `main` i `extended` s'ignoren; només es carreguen les funcions definides i les importacions transitives. Els imports circulars es detecten i generen un error.

**Directiva `extended`**: la directiva `extended` habilita l'ús de `compair` i `primrec` en el fitxer on apareix. Si un script importa un fitxer que ja declara `extended`, no cal repetir-la: els operadors extesos queden disponibles automàticament a través de l'import. Això evita que el programador hagi de conèixer els detalls interns dels mòduls que importa.

**`primrec f g h`**: itera `i` de 0 fins a `x`. Si `f(i) != 0` (cas base), `current = g(i)`. Altrament, `current = h(<i.seq>)` on `seq = <s(i-1).<s(i-2)...s(0)>>`. El resultat final és `s(x)`. Aquesta convenció permet que el pas recursiu accedeixi a `i` amb `fst` i a `s(i-1)` amb `comp fst snd`.

**Errors lèxics**: s'afegeix la regla `LEXICAL_ERROR : . ;` al final de la gramàtica perquè el lexer absorbeixi qualsevol símbol no reconegut sense aturar-se. Els missatges d'error del lexer i del parser es desactiven amb `removeErrorListeners()`; en lloc d'això, es comprova `getNumberOfSyntaxErrors()` després del parse i es reporta el nombre d'errors per stderr. El programa no es deté mai per errors sintàctics.

## Jocs de proves

Els scripts de `tests/` inclouen els exercicis del enunciat i casos límit addicionals. Cada script té un `.inp` i un `.out` associats (excepte els fitxers d'error, que produeixen sortida per stderr). Per executar-los tots:

```bash
python3 run_tests.py
```
