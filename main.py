import game, agent, train, torch
from torch.optim import Adam
from collections import deque
import matplotlib.pyplot as plt
import numpy as np

total_episodes = 10000
copy_episode = 100
current_episode = 1

modelA = agent.DQLAgent()
targetA = agent.DQLAgent()
targetA.load_state_dict(modelA.state_dict())

modelB = agent.DQLAgent()
targetB = agent.DQLAgent()
targetB.load_state_dict(modelB.state_dict())

optimA = Adam(params=modelA.parameters(), lr=train.alpha)
optimB = Adam(params=modelB.parameters(), lr=train.alpha)

memA = deque()
memB = deque()

scoreA = []
scoreB = []

game.setup()
while current_episode <= total_episodes:
    game.reset()
    errorA = []
    errorB = []

    while True:
        sia = game.get_p1_state()
        sib = game.get_p2_state()

        aa = train.take_action(modelA, sia)
        ab = train.take_action(modelB, sib)

        ra, rb, sfa, sfb, done = game.step(aa-1, ab-1)

        train.add_memory(sia, aa, ra, sfa, done, memA)
        train.add_memory(sib, ab, rb, sfb, done, memB)

        errorA.append(train.learn_batch(modelA, targetA, optimA, memA))
        errorB.append(train.learn_batch(modelB, targetB, optimB, memB))

        if done:
            break

    scoreA.append(game.p1_score)
    scoreB.append(game.p2_score)

    if current_episode % copy_episode == 0:
        targetA.load_state_dict(modelA.state_dict())
        targetB.load_state_dict(modelB.state_dict())

    print(f'Episode {current_episode}:  Epsilon: {train.epsilon}    A: {np.array(errorA).mean()}    B: {np.array(errorB).mean()}')
    train.decay_epsilon()
    current_episode += 1

game.quit_game()

torch.save(modelA.state_dict(), 'models/modelPlayer1.pt')
torch.save(modelB.state_dict(), 'models/modelPlayer2.pt')

plt.plot(scoreA)
plt.plot(scoreB)

plt.show()