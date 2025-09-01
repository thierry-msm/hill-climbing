import random
from typing import List, Tuple, Dict, Optional
#py -3 n_rainhas.py

def random_state(n: int) -> List[int]:
    """
    Gera um estado aleatório com uma rainha por coluna.
    state[c] = linha da rainha na coluna c
    """
    return [random.randrange(n) for _ in range(n)]

def count_attacking_pairs(state: List[int]) -> int:
    """
    Conta o número de pares de rainhas que se atacam.
    Critérios de ataque:
      - Mesma linha: state[i] == state[j]
      - Mesma diagonal: abs(state[i] - state[j]) == abs(i - j)
    """
    attacks = 0
    n = len(state)
    for i in range(n):
        for j in range(i + 1, n):
            same_row = state[i] == state[j]
            same_diag = abs(state[i] - state[j]) == abs(i - j)
            if same_row or same_diag:
                attacks += 1
    return attacks

def generate_best_neighbor(state: List[int]) -> Tuple[List[int], int]:
    """
    Gera todos os vizinhos movendo uma rainha dentro da mesma coluna para outra linha,
    calcula a heurística (nº de pares que se atacam) e retorna um dos melhores vizinhos
    (em caso de empate, escolhe aleatoriamente entre os melhores).
    Retorna:
      - best_state: o estado vizinho escolhido
      - best_attacks: o nº de pares que se atacam desse vizinho
    """
    n = len(state)
    current = state
    best_states = []
    best_attacks = None

    for col in range(n):
        current_row = current[col]
        for new_row in range(n):
            if new_row == current_row:
                continue
            neighbor = current.copy()
            neighbor[col] = new_row
            attacks = count_attacking_pairs(neighbor)

            if best_attacks is None or attacks < best_attacks:
                best_attacks = attacks
                best_states = [neighbor]
            elif attacks == best_attacks:
                best_states.append(neighbor)

    # Em caso de empate, escolher aleatoriamente entre os melhores vizinhos
    if best_states:
        return random.choice(best_states), best_attacks
    else:
        # Se não gerou vizinhos (só acontece para N=0 ou N=1), retorna o próprio
        return current.copy(), count_attacking_pairs(current)

def hill_climbing_n_queens(
    n: int,
    max_iters: int = 10000,
    seed: Optional[int] = None,
    verbose: bool = False
) -> Dict:
    """
    Executa o hill climbing para o problema das N-Rainhas.
    Parâmetros:
      - n: número de rainhas/colunas/linhas
      - max_iters: limite de iterações para evitar laços infinitos
      - seed: semente opcional para reprodutibilidade
      - verbose: se True, imprime progresso

    Retorna um dicionário com:
      - solution: estado final (lista de linhas por coluna)
      - attacks: nº de pares de rainhas se atacando no estado final
      - steps: iterações executadas
      - stuck: True se parou em máximo local (sem melhoria), False se encontrou solução
    """
    if seed is not None:
        random.seed(seed)

    state = random_state(n)
    current_attacks = count_attacking_pairs(state)

    if verbose:
        print(f"Estado inicial: {state} | ataques = {current_attacks}")

    steps = 0
    for steps in range(1, max_iters + 1):
        if current_attacks == 0:
            # Solução encontrada
            if verbose:
                print(f"Solução encontrada em {steps - 1} passos.")
            return {
                "solution": state,
                "attacks": 0,
                "steps": steps - 1,
                "stuck": False
            }

        neighbor, neighbor_attacks = generate_best_neighbor(state)

        if neighbor_attacks >= current_attacks:
            # Ficou preso em um máximo local (nenhuma melhoria)
            if verbose:
                print(f"Máximo local atingido em {steps - 1} passos.")
                print(f"Estado: {state} | ataques = {current_attacks}")
            return {
                "solution": state,
                "attacks": current_attacks,
                "steps": steps - 1,
                "stuck": True
            }

        # Move para o melhor vizinho
        state = neighbor
        current_attacks = neighbor_attacks

        if verbose and steps % 50 == 0:
            print(f"Passo {steps}: ataques = {current_attacks}")

    # Limite de iterações atingido
    if verbose:
        print(f"Limite de iterações atingido ({max_iters}).")
    return {
        "solution": state,
        "attacks": current_attacks,
        "steps": max_iters,
        "stuck": current_attacks != 0
    }

def print_board(state: List[int]) -> None:
    """
    Imprime o tabuleiro no console, marcando Q para as rainhas e . para casas vazias.
    state[c] = linha da rainha na coluna c
    """
    n = len(state)
    for r in range(n):
        row = []
        for c in range(n):
            row.append("Q" if state[c] == r else ".")
        print(" ".join(row))

def hill_climbing_with_random_restarts(
    n: int,
    restarts: int = 50,
    max_iters_per_restart: int = 2000,
    seed: Optional[int] = None,
    verbose: bool = False
) -> Dict:
    """
    Executa hill climbing com reinícios aleatórios:
    - Faz múltiplas tentativas independentes.
    - Retorna assim que encontra solução (ataques = 0) ou, caso não encontre,
      retorna o melhor resultado dentre as tentativas.

    Parâmetros:
      - n: número de rainhas
      - restarts: número de reinícios (tentativas)
      - max_iters_per_restart: iterações por tentativa
      - seed: semente opcional
      - verbose: se True, imprime progresso e resultado parcial de cada tentativa

    Retorno: dicionário com melhor/primeiro resultado encontrado
    """
    if seed is not None:
        random.seed(seed)

    best_result = None

    for attempt in range(restarts + 1):
        result = hill_climbing_n_queens(
            n=n,
            max_iters=max_iters_per_restart,
            seed=None,  # manter aleatoriedade a cada tentativa
            verbose=False
        )
        if verbose:
            print(f"Tentativa {attempt+1}/{restarts+1} | ataques = {result['attacks']} | "
                  f"passos = {result['steps']} | stuck = {result['stuck']}")

        # Se encontrou solução, retorna imediatamente
        if result["attacks"] == 0:
            if verbose:
                print("Solução encontrada com reinícios aleatórios.")
            return result

        # Guarda o melhor resultado parcial
        if best_result is None or result["attacks"] < best_result["attacks"]:
            best_result = result

    return best_result
    
if __name__ == "__main__":
    n = 8
                                                        #149 = 0 ataques
    result = hill_climbing_n_queens(n, max_iters=10000, seed=149, verbose=True)
    print("\nResultado final:")
    print(f"Ataques: {result['attacks']}")
    print(f"Passos: {result['steps']}")
    print(f"Ficou preso? {result['stuck']}")
    print("\nTabuleiro:")
    print_board(result["solution"])