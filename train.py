import random, itertools, torch
import numpy as np
from torch.nn import MSELoss

gamma = 0.99
alpha = 0.001

epsilon = 1.0
e_decay = 0.0001

batch_size = 64
mem_size = 1000000

loss_fn = MSELoss()

def decay_epsilon():
    global epsilon, e_decay

    if epsilon - e_decay < 0.0 or epsilon < 0.01:
        return
    epsilon -= e_decay

def add_memory(si, a, r, sf, done, mem_buffer):
    global mem_size

    memory = (si, a, r, sf, done)
    if len(mem_buffer) >= mem_size:
        mem_buffer.popleft()

    mem_buffer.append(memory)

def take_action(model, S):
    global epsilon

    model.eval()
    S = torch.FloatTensor(np.array(S))
    q_values = model(S)
    
    if random.random() > epsilon:
        return q_values.argmax().item()
    return random.randint(0, 2)

def select_batch(mem_buffer):
    global batch_size

    if len(mem_buffer) <= batch_size:
        return list(itertools.islice(mem_buffer, 0, len(mem_buffer)))
    
    r = random.randint(0, len(mem_buffer)-batch_size)
    return list(itertools.islice(mem_buffer, r, r+batch_size))

def learn_batch(model, target, optimizer, mem_buffer):
    statesi = []
    actions = []
    rewards = []
    statesf = []
    dones = []
    batch = select_batch(mem_buffer)

    for si, a, r, sf, done in batch:
        statesi.append(si)
        actions.append(a)
        rewards.append(r)
        statesf.append(sf)
        dones.append(done)

    statesi = torch.FloatTensor(np.array(statesi))
    actions = torch.LongTensor(np.array(actions))
    rewards = torch.FloatTensor(np.array(rewards))
    statesf = torch.FloatTensor(np.array(statesf))
    dones = torch.FloatTensor(np.array(dones))

    model.train()
    target.eval()

    model_qs = model(statesi).gather(1, actions.unsqueeze(1))
    with torch.no_grad():
        target_qs = target(statesf).max(1)[0]
        loss_qs = rewards + (1 - dones) * gamma * target_qs

    loss = loss_fn(model_qs.squeeze(), loss_qs)

    loss.backward()
    optimizer.step()
    optimizer.zero_grad()

    return loss.item()