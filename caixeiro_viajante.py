import random
from typing import List, Tuple, Optional, Dict
#py -3 caixeiro_viajante.py
# Tipo para a matriz de distâncias: D[i][j] é a distância de i para j.
Matriz = List[List[float]]


def validar_matriz(D: Matriz) -> None:
    """
    Verifica se a matriz de distâncias é quadrada e possui diagonal zero.
    Não é obrigatório ser simétrica, mas é comum no PCV simétrico.
    Lança AssertionError se algo estiver inconsistente.
    """
    n = len(D)
    assert n > 1, "A matriz de distâncias deve ter pelo menos 2 cidades."
    for i, linha in enumerate(D):
        assert len(linha) == n, "A matriz de distâncias deve ser quadrada (n x n)."
        assert linha[i] == 0, f"A distância D[{i}][{i}] deve ser 0 (diagonal)."


def distancia_total(rota: List[int], D: Matriz) -> float:
    """
    Calcula a distância total percorrendo a rota e retornando ao início (ciclo).
    Ex.: rota [0, 2, 1] computa D[0][2] + D[2][1] + D[1][0].
    """
    n = len(rota)
    total = 0.0
    for i in range(n - 1):
        a, b = rota[i], rota[i + 1]
        total += D[a][b]
    # fecha o ciclo voltando à cidade inicial
    total += D[rota[-1]][rota[0]]
    return total


def rota_aleatoria(n: int, rng: random.Random) -> List[int]:
    """
    Gera uma rota inicial aleatória (permutação das cidades 0..n-1).
    """
    rota = list(range(n))
    rng.shuffle(rota)
    return rota


def todas_duplas_swap(n: int) -> List[Tuple[int, int]]:
    """
    Gera todas as duplas de índices (i, j) com i < j para o operador swap (troca).
    Essas duplas representam vizinhos que trocam as cidades das posições i e j. (vizinhos que serão considerados)
    Gera exatamente C(n, 2) vizinhos, isto é, todas as trocas possíveis de duas posições, sem duplicatas e sem i == j.
    """
    pares = []
    for i in range(n - 1):
        for j in range(i + 1, n):
            pares.append((i, j))
    return pares


def aplicar_swap(rota: List[int], i: int, j: int) -> List[int]:
    """
    Retorna uma nova rota resultante de trocar as posições i e j na rota dada.
    """
    nova = rota[:]            # copia para não modificar a original
    nova[i], nova[j] = nova[j], nova[i]
    return nova


def vizinhanca_best_improvement(rota: List[int], D: Matriz) -> Tuple[List[int], float, Optional[Tuple[int, int]]]:
    """
    Explora TODA a vizinhança de swap (melhor melhora - best improvement).
    Retorna:
      - a melhor rota vizinha encontrada (se houver melhora) OU a rota original se não houver,
      - a distância dessa melhor rota (ou a distância atual se não houver melhora),
      - o par (i, j) que produziu a melhora (ou None se não houve melhoria).

    Obs.: Complexidade O(n^3) no pior caso (para cada par, reavalia a distância O(n)).
    """
    atual_dist = distancia_total(rota, D)
    n = len(rota)
    melhor_rota = rota
    melhor_dist = atual_dist
    melhor_par = None

    for i in range(n - 1):
        for j in range(i + 1, n):
            cand = aplicar_swap(rota, i, j)
            cand_dist = distancia_total(cand, D)
            if cand_dist < melhor_dist:
                melhor_dist = cand_dist
                melhor_rota = cand
                melhor_par = (i, j)

    return melhor_rota, melhor_dist, melhor_par


def vizinhanca_first_improvement(rota: List[int], D: Matriz, rng: random.Random) -> Tuple[List[int], float, Optional[Tuple[int, int]]]:
    """
    Explora a vizinhança de swap em ordem ALEATÓRIA e aceita a PRIMEIRA melhoria encontrada.
    Retorna a primeira rota melhor (se houver), sua distância e o par (i, j).
    Se não encontrar melhora, retorna a rota original, sua distância e None.

    Em geral encontra melhoras mais rapidamente que o best-improvement em instâncias médias,
    mas pode precisar de mais iterações para convergir.
    """
    atual_dist = distancia_total(rota, D)
    n = len(rota)

    # Embaralha a ordem dos pares (i, j) para "first improvement"
    pares = todas_duplas_swap(n)
    rng.shuffle(pares)

    for (i, j) in pares:
        cand = aplicar_swap(rota, i, j)
        cand_dist = distancia_total(cand, D)
        if cand_dist < atual_dist:
            return cand, cand_dist, (i, j)

    # Sem melhora
    return rota, atual_dist, None


def hill_climbing_tsp(
    D: Matriz,
    seed: Optional[int] = None,
    estrategia: str = "best",  # "best" (best-improvement) ou "first" (first-improvement)
    max_iter: Optional[int] = None,  # limite de iterações (opcional)
) -> Dict[str, object]:
    """
    Resolve o PCV com Hill Climbing a partir de uma matriz de distâncias.

    Parâmetros:
      - D: matriz de distâncias (quadrada). D[i][j] é a distância de i para j.
      - seed: semente para reprodutibilidade (opcional).
      - estrategia: "best" explora toda a vizinhança; "first" aceita a primeira melhora.
      - max_iter: número máximo de iterações de melhoria (opcional).

    Retorna um dicionário com:
      - "melhor_rota": lista de índices das cidades na ordem da visita
      - "melhor_distancia": custo total (ciclo fechado)
      - "iteracoes": quantidade de iterações de melhoria realizadas
      - "historico": lista de custos por iteração (inclui custo inicial)
      - "seed": a semente usada
      - "estrategia": estratégia usada ("best" ou "first")
    """
    # 1) Valida a matriz
    validar_matriz(D)
    n = len(D)

    # 2) Cria um RNG independente e reprodutível (se seed for fornecida)
    rng = random.Random(seed)

    # 3) Gera uma rota inicial aleatória
    atual_rota = rota_aleatoria(n, rng)
    atual_dist = distancia_total(atual_rota, D)

    historico = [atual_dist]
    iteracoes = 0

    # 4) Loop de melhoria até não haver mais melhorias (ótimo local) ou atingir max_iter
    while True:
        if max_iter is not None and iteracoes >= max_iter:
            break

        if estrategia == "best":
            nova_rota, nova_dist, par = vizinhanca_best_improvement(atual_rota, D)
        elif estrategia == "first":
            nova_rota, nova_dist, par = vizinhanca_first_improvement(atual_rota, D, rng)
        else:
            raise ValueError("estrategia deve ser 'best' ou 'first'")

        # 5) Decisão: aceitamos a melhora se o custo reduziu
        if par is not None and nova_dist < atual_dist:
            atual_rota = nova_rota
            atual_dist = nova_dist
            historico.append(atual_dist)
            iteracoes += 1
        else:
            # Não houve melhoria na vizinhança: atingimos um ótimo local
            break

    return {
        "melhor_rota": atual_rota,
        "melhor_distancia": atual_dist,
        "iteracoes": iteracoes,
        "historico": historico,
        "seed": seed,
        "estrategia": estrategia,
    }


def formatar_rota(rota: List[int], nomes: Optional[List[str]] = None) -> str:
    """
    Formata a rota para impressão.
    - Se 'nomes' for fornecido (ex.: ["A","B","C"]), usa os rótulos.
    - Caso contrário, imprime os índices (ex.: 0->1->2->0).
    """
    if nomes is None:
        seq = [str(i) for i in rota]
        return " -> ".join(seq) + " -> " + seq[0]
    else:
        seq = [nomes[i] for i in rota]
        return " -> ".join(seq) + " -> " + seq[0]


if __name__ == "__main__":
    # EXEMPLO DE USO
    # Matriz de distâncias (simétrica, diagonal zero). Índices 0..5 representam cidades A..F.
    D = [
        [0, 12, 10, 19,  8, 14],
        [12, 0,  3,  7,  2,  6],
        [10, 3,  0,  4,  9,  5],
        [19, 7,  4,  0, 11, 13],
        [8,  2,  9, 11,  0,  1],
        [14, 6,  5, 13,  1,  0],
    ]
    nomes = ["A", "B", "C", "D", "E", "F"]

    # Você pode alterar a seed para reproduzir o mesmo resultado
    seed = 42

    # Estratégia "best": explora toda a vizinhança e pega a MELHOR melhoria a cada iteração
    resultado_best = hill_climbing_tsp(D, seed=seed, estrategia="best")
    print("=== Hill Climbing (Best-Improvement) ===")
    print("Rota:", formatar_rota(resultado_best["melhor_rota"], nomes))
    print("Distância:", resultado_best["melhor_distancia"])
    print("Iterações de melhoria:", resultado_best["iteracoes"])
    print("Histórico de custos:", resultado_best["historico"])
    print()

    # Estratégia "first": aceita a PRIMEIRA melhoria encontrada (ordem aleatória dos vizinhos)
    resultado_first = hill_climbing_tsp(D, seed=seed, estrategia="first")
    print("=== Hill Climbing (First-Improvement) ===")
    print("Rota:", formatar_rota(resultado_first["melhor_rota"], nomes))
    print("Distância:", resultado_first["melhor_distancia"])
    print("Iterações de melhoria:", resultado_first["iteracoes"])
    print("Histórico de custos:", resultado_first["historico"])