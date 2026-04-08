# Tunnel: Research Informs Design

> Created: 2026-04-08
> Connects: my-research <> my-project

## Core Insight

The "tool orchestration" pattern from harness engineering maps directly to our API gateway:
different request types get routed to different processing pipelines, just like an agent harness
routes different tasks to different tools. This isn't just an analogy -- the design principles
(constrain options, verify outputs, maintain state) apply 1:1.

## Where to Apply

- API gateway middleware design: use the guide/sensor pattern (feedforward + feedback)
- Request routing: fewer endpoints = better (Vercel's finding about reducing tools)
- Error handling: implement verification loops at each pipeline stage
