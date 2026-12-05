"""Глава 5: REINFORCE, REINFORCE с baseline и 1-step actor-critic на CartPole. Линейная softmax-политика, numpy."""
import sys
import numpy as np
import gymnasium as gym

GAMMA = 0.99


def feats(s):  # признаки критика: сетка 10 x 10 по углу шеста и угловой скорости, плюс константа
    f = np.zeros(101)
    f[0] = 1.0
    i = min(9, max(0, int((s[2] + 0.25) / 0.5 * 10)))
    j = min(9, max(0, int((s[3] + 2.0) / 4.0 * 10)))
    f[1 + i * 10 + j] = 1.0
    return f


def softmax(z):
    e = np.exp(z - z.max())
    return e / e.sum()


def run(algo, seed, episodes, a_theta=0.01, a_w=0.1):
    rng = np.random.default_rng(seed)
    env = gym.make("CartPole-v1")
    theta = np.zeros((2, 4))
    w = np.zeros(len(feats(np.zeros(4))))
    scores, grad_norms = [], []
    for ep in range(episodes):
        s, _ = env.reset(seed=seed * 1000 + ep)
        traj, done, I = [], False, 1.0
        total, gn = 0.0, []
        while not done:
            pi = softmax(theta @ s)
            a = int(rng.random() < pi[1])
            s2, r, term, trunc, _ = env.step(a)
            done = term or trunc
            score = -np.outer(pi, s)
            score[a] += s                     # grad ln pi(a|s) = (1[a=b] - pi_b) * s
            if algo == "ac":                  # обновляем на каждом шаге
                v2 = 0.0 if term else w @ feats(s2)
                delta = r + GAMMA * v2 - w @ feats(s)
                w += a_w * delta * feats(s)
                g = I * delta * score
                theta += a_theta * g
                gn.append(np.linalg.norm(g))
                I *= GAMMA
            else:
                traj.append((s, score, r))
            total += r
            s = s2
        if algo != "ac":                      # обновляем после эпизода
            G, Gs = 0.0, []
            for _, _, r in reversed(traj):
                G = r + GAMMA * G
                Gs.append(G)
            Gs.reverse()
            for t, (st, score, _) in enumerate(traj):
                delta = Gs[t] - (w @ feats(st) if algo == "baseline" else 0.0)
                if algo == "baseline":
                    w += a_w * 0.01 * delta * feats(st)  # критик в Монте-Карло учится медленнее: цели шумные
                g = GAMMA ** t * delta * score
                theta += a_theta * g
                gn.append(np.linalg.norm(g))
        scores.append(total)
        grad_norms.append(np.mean(gn))
    env.close()
    return np.array(scores), np.array(grad_norms)


if __name__ == "__main__":
    episodes, seeds = 150, 3
    configs = [("reinforce", 0.01), ("baseline", 0.01), ("ac", 0.01), ("baseline", 0.1), ("ac", 0.1)]
    for algo, a_theta in configs:
        res = [run(algo, sd, episodes, a_theta=a_theta) for sd in range(seeds)]
        sc = np.mean([r[0] for r in res], axis=0)
        gn = np.mean([r[1] for r in res], axis=0)
        print(f"{algo:10s} alpha_theta={a_theta:<5} эпизоды 1-20: {sc[:20].mean():6.1f}  эпизоды 131-150: {sc[-20:].mean():6.1f}  "
              f"норма градиента в конце: {gn[-20:].mean():7.2f}")
