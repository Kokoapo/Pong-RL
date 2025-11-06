import torch, game, agent, train

modelA = agent.DQLAgent()
modelB = agent.DQLAgent()

modelA.load_state_dict(torch.load('models/modelPlayer1.pt'))
modelB.load_state_dict(torch.load('models/modelPlayer2.pt'))

train.epsilon = 0.01

game.setup()
game.reset()
while(True):
    sia = game.get_p1_state()
    sib = game.get_p2_state()

    aa = train.take_action(modelA, sia)
    ab = train.take_action(modelB, sib)

    ra, rb, sfa, sfb, done = game.step(aa-1, ab-1)

    if done:
        game.reset()

    key_pressed = False
    keys = game.pygame.key.get_pressed()
    for k in keys:
        if k == game.pygame.K_RETURN:
            key_pressed = True
    if key_pressed:
        break

game.quit_game()