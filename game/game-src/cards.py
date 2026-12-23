"""Each card supplies a reference, two one-line edits, and input/output pairs."""
deck = []


def card(title, level, prompt, hint, code, edits, *tests):
    lines = code.strip().splitlines()
    bugs = []
    for before, after in edits:
        i, = [i for i, line in enumerate(lines) if before in line]
        bugs.append([i + 1, lines[i].replace(before, after)])
    deck.append(dict(number=len(deck)+1, id=title.lower().replace(' ', '-'),
                     title=title, difficulty=level, track=track, topic=topic,
                     prompt=prompt, hint=hint, code=code.strip(), bugs=bugs,
                     lines=[i+1 for i, line in enumerate(lines) if i and not line.strip().startswith(('else:', 'import ', 'from '))],
                     entry='solve', tests=tests))


track = 'Distributed systems'
topic = 'Replication and consistency'

card('Write Quorum', 'Easy',
     'A write needs a strict majority of n replicas. Return True if enough distinct replica IDs acknowledged it. All IDs are valid, but retries may repeat them.',
     'Count each replica once. An even split is insufficient.',
     """
def solve(n, acks):
    voters = set(acks)
    needed = n // 2 + 1
    return len(voters) >= needed
""", [('set(acks)', 'list(acks)'), ('// 2 + 1', '// 2')],
     ([5, [1, 1, 3]], False), ([3, [1, 2]], True), ([4, [1, 2]], False), ([1, []], False))

card('Read Repair', 'Easy',
     'Replicas report integer versions in replica order. Return the zero-based indices of replicas behind the newest version. An empty poll needs no repairs.',
     'Find the highest observed version before selecting stale indices.',
     """
def solve(versions):
    latest = max(versions, default=0)
    stale = []
    for i, version in enumerate(versions):
        if version < latest:
            stale.append(i)
    return stale
""", [('max(', 'min('), ('< latest', '<= latest')],
     ([[3, 5, 5, 2]], [0, 3]), ([[]], []), ([[2, 2]], []), ([[1, 4]], [0]))

card('Vector Clock Order', 'Medium',
     'Compare equal-length vector clocks a and b. Return "before" if a is componentwise no larger and strictly smaller somewhere, "after" for the reverse, "equal" for a tie, or "concurrent" otherwise.',
     'Track whether either clock leads in any dimension. Both flags can be true.',
     """
def solve(a, b):
    less = any(x < y for x, y in zip(a, b))
    more = any(x > y for x, y in zip(a, b))
    if less and more:
        return "concurrent"
    if less:
        return "before"
    return "after" if more else "equal"
""", [('x < y', 'x <= y'), ('less and more', 'less or more')],
     ([[2, 1], [1, 3]], 'concurrent'), ([[1, 2], [1, 3]], 'before'),
     ([[3], [3]], 'equal'), ([[4, 0], [2, 0]], 'after'))

card('Raft Commit Index', 'Hard',
     'In a fixed cluster, terms lists log terms starting at index 1. Each match value is a replica’s highest matching index, including the leader. Return the largest index above committed replicated by a strict majority and from the current term. Otherwise keep committed.',
     'Scan backward. An older-term entry cannot advance the commit index directly.',
     """
def solve(terms, match, current, committed):
    for i in range(len(terms), committed, -1):
        if terms[i - 1] != current:
            continue
        votes = sum(m >= i for m in match)
        if votes > len(match) // 2:
            return i
    return committed
""", [('!= current', '== current'), ('m >= i', 'm > i')],
     ([[1, 2, 2], [3, 2, 1], 2, 0], 2), ([[1, 2], [2, 1, 1], 2, 0], 0),
     ([[1, 2], [2, 2, 1, 1], 2, 1], 1), ([[], [0], 1, 0], 0))

topic = 'Routing and resilience'

card('Hash Ring Lookup', 'Easy',
     'Given sorted, unique token positions on a nonempty ring, return the first token at or clockwise after key. Wrap to the smallest token if needed.',
     'An exact match owns its key. Binary search finds the lower bound.',
     """
def solve(tokens, key):
    from bisect import bisect_left
    i = bisect_left(tokens, key)
    return tokens[i % len(tokens)]
""", [('bisect_left(tokens, key)', 'bisect_left(tokens, key + 1)'), ('i % len(tokens)', 'min(i, len(tokens) - 1)')],
     ([[2, 7, 10], 8], 10), ([[2, 7], 7], 7), ([[3, 8], 9], 3), ([[5], 0], 5))

card('Retry Schedule', 'Easy',
     'Return the absolute times of the next count retries starting from time zero. Start with delay base, double after each retry, and cap every delay at cap. All parameters are nonnegative integers.',
     'Cap the interval, then add it to the running time.',
     """
def solve(base, cap, count):
    times = []
    now = 0
    for i in range(count):
        now += min(base * 2**i, cap)
        times.append(now)
    return times
""", [('min(', 'max('), ('now +=', 'now =')],
     ([2, 5, 4], [2, 6, 11, 16]), ([9, 3, 1], [3]), ([1, 2, 0], []), ([1, 2, 2], [1, 3]))

card('Token Bucket', 'Medium',
     'Start full at time zero. Refill rate tokens per second up to capacity. For sorted integer arrival times, return whether each request can consume one token. A rejection costs nothing.',
     'Apply elapsed refill before each request, even after a rejection.',
     """
def solve(capacity, rate, arrivals):
    tokens = capacity
    last = 0
    accepted = []
    for t in arrivals:
        tokens = min(capacity, tokens + (t - last) * rate)
        last = t
        accepted.append(tokens >= 1)
        if tokens:
            tokens -= 1
    return accepted
""", [('t - last', 't'), ('tokens >= 1', 'tokens > 1')],
     ([2, 1, [0, 0, 0, 1, 1]], [True, True, False, True, False]),
     ([1, 2, [8, 8]], [True, False]), ([1, 0, [0, 9]], [True, False]), ([3, 1, []], []))

card('Sliding Window Limit', 'Medium',
     'For sorted request times, return the indices accepted under a limit of k accepted requests in (t - width, t]. Both k and width are positive. Exclude rejected requests from future counts.',
     'Evict timestamps at the left boundary before checking capacity.',
     """
def solve(times, width, k):
    from collections import deque
    recent = deque()
    result = []
    for i, t in enumerate(times):
        while recent and recent[0] <= t - width:
            recent.popleft()
        if len(recent) < k:
            recent.append(t)
            result.append(i)
    return result
""", [('<= t', '< t'), ('< k', '<= k')],
     ([[0, 1, 2, 5, 5], 5, 2], [0, 1, 3]), ([[3, 3, 4], 1, 1], [0, 2]),
     ([[1, 1, 4, 4], 3, 2], [0, 1, 2, 3]), ([[], 3, 1], []))

topic = 'Streams and recovery'

card('Idempotent Replay', 'Easy',
     'Each event is [request ID, delta]. Return the total delta after applying only the first occurrence of each ID, even if a retry carries a different amount.',
     'Remember IDs across the entire replay, including nonadjacent retries.',
     """
def solve(events):
    seen = set()
    total = 0
    for key, delta in events:
        if key not in seen:
            seen.add(key)
            total += delta
    return total
""", [('not in', 'in'), ('seen.add(key)', 'seen.add(delta)')],
     ([[[1, 8], [2, -3], [1, 5]]], 5), ([[]], 0), ([[[3, 2], [4, 2]]], 4),
     ([[[7, 0], [7, 4]]], 0))

card('Safe Consumer Offset', 'Medium',
     'Starting at the next unread offset start, completed offsets arrive out of order. After each completion return the first offset still missing. Ignore duplicates and offsets below start.',
     'Buffer completions beyond a gap. One arrival can release several offsets.',
     """
def solve(start, completed):
    pending = set()
    offsets = []
    for x in completed:
        if x >= start:
            pending.add(x)
        while start in pending:
            pending.remove(start)
            start += 1
        offsets.append(start)
    return offsets
""", [('while start', 'if start'), ('x >= start', 'x > start')],
     ([3, [4, 5, 3, 4]], [3, 3, 6, 6]), ([0, [0, 0, 2]], [1, 1, 1]),
     ([2, []], []), ([1, [0, 1]], [1, 2]))

card('Global Watermark', 'Medium',
     'Each [partition, time] updates one of n partitions numbered from zero. After each event return -1 until all partitions report, then the minimum of their maximum observed times. Times are nonnegative.',
     'An old event cannot move a partition backward. The slowest partition bounds progress.',
     """
def solve(n, events):
    latest = [-1] * n
    result = []
    for p, t in events:
        latest[p] = max(latest[p], t)
        result.append(min(latest))
    return result
""", [('max(latest[p], t)', 't'), ('min(latest)', 'max(latest)')],
     ([2, [[0, 5], [1, 3], [1, 1], [1, 9]]], [-1, 3, 3, 5]),
     ([1, [[0, 0]]], [0]), ([3, [[2, 1]]], [-1]), ([2, []], []))

card('Checkpoint Barriers', 'Hard',
     'Each of n workers reports strictly increasing checkpoint IDs starting at 1 without gaps. Given [worker, ID] reports in arrival order, return the IDs as they become complete across all workers.',
     'Workers may run ahead. Keep a separate count per checkpoint.',
     """
def solve(n, reports):
    counts = {}
    ready = []
    for worker, epoch in reports:
        counts[epoch] = counts.get(epoch, 0) + 1
        if counts[epoch] == n:
            ready.append(epoch)
            del counts[epoch]
    return ready
""", [('== n', '== 1'), ('append(epoch)', 'append(worker)')],
     ([2, [[0, 1], [0, 2], [1, 1]]], [1]), ([1, [[0, 1], [0, 2]]], [1, 2]),
     ([2, [[0, 1]]], []), ([3, []], []))

track = 'ML infrastructure'
topic = 'Data pipelines'

card('Shard an Epoch', 'Easy',
     'Distribute samples in their given order across world workers by round robin. Return the samples for zero-based rank. Do not pad or drop the tail.',
     'Assign by position in the epoch, independent of sample ID.',
     """
def solve(samples, world, rank):
    shard = []
    for i, sample in enumerate(samples):
        if i % world == rank:
            shard.append(sample)
    return shard
""", [('i %', 'sample %'), ('== rank', '!= rank')],
     ([[8, 9, 4, 6, 5], 2, 1], [9, 6]), ([[7], 4, 2], []),
     ([[7, 2, 3], 2, 0], [7, 3]), ([[], 1, 0], []))

card('Padding Waste', 'Easy',
     'For each batch of sequence lengths, pad every sequence to the longest in that batch. Return the total number of padding tokens across all batches. Empty batches cost zero.',
     'Subtract the number of real tokens from each padded rectangle.',
     """
def solve(batches):
    waste = 0
    for batch in batches:
        width = max(batch, default=0)
        waste += width * len(batch) - sum(batch)
    return waste
""", [('max(', 'min('), ('waste +=', 'waste =')],
     ([[[2, 5], [4, 1, 2]]], 8), ([[[], [1]]], 0), ([[[0, 3]]], 3), ([[]], 0))

card('Point-in-Time Feature', 'Medium',
     'Feature values are sorted by unique timestamps in times. For each query time, return the most recent value at or before it. Use -1 if no feature existed yet. Never read a future value.',
     'Find the first timestamp strictly after each query, then step back one position.',
     """
def solve(times, values, queries):
    from bisect import bisect_right
    result = []
    for t in queries:
        i = bisect_right(times, t) - 1
        result.append(values[i] if i >= 0 else -1)
    return result
""", [('times, t)', 'times, t - 1)'), ('i >= 0', 'i > 0')],
     ([[2, 6], [8, 3], [1, 2, 5, 6, 9]], [-1, 8, 8, 3, 3]),
     ([[], [], [1]], [-1]), ([[0], [2], []], []), ([[1], [0], [3, 1]], [0, 0]))

card('Pipeline Critical Path', 'Hard',
     'Stages run in parallel once all dependencies finish. For each stage i, parents[i] contains only earlier indices. Given durations, return the earliest time the entire pipeline finishes. An empty pipeline takes zero.',
     'Keep finish times in index order. Wait for the latest parent, including on branches that merge.',
     """
def solve(durations, parents):
    finish = []
    for i, cost in enumerate(durations):
        start = max((finish[j] for j in parents[i]), default=0)
        finish.append(start + cost)
    return max(finish, default=0)
""", [('start = max', 'start = min'), ('start + cost', 'cost')],
     ([[2, 5, 3, 4], [[], [], [0, 1], [0]]], 8), ([[], []], 0),
     ([[8, 1], [[], []]], 8), ([[1, 2, 3], [[], [0], [1]]], 6))

topic = 'Distributed training'

card('Gradient Accumulation', 'Easy',
     'Return the one-based microbatch numbers at which to update the optimizer. Step after every k microbatches and flush a final partial group. k is positive.',
     'A full group and the last batch can coincide. Emit only one update then.',
     """
def solve(count, k):
    steps = []
    for i in range(1, count + 1):
        if i % k == 0 or i == count:
            steps.append(i)
    return steps
""", [(' or i', ' and i'), ('count + 1', 'count')],
     ([7, 3], [3, 6, 7]), ([6, 3], [3, 6]), ([0, 2], []), ([2, 5], [2]))

card('Weighted All-Reduce', 'Medium',
     'Each worker reports a mean gradient vector and a positive sample count. Return the global sample mean for each coordinate. At least one worker participates and vector sizes match.',
     'Weight each local mean by its count before summing. Divide by the total sample count.',
     """
def solve(grads, counts):
    total = sum(counts)
    result = []
    for column in zip(*grads):
        weighted = sum(g * n for g, n in zip(column, counts))
        result.append(weighted / total)
    return result
""", [('g * n', 'g'), ('sum(counts)', 'len(counts)')],
     ([[[1, 4], [5, 0]], [1, 3]], [4, 1]), ([[[2], [3]], [1, 1]], [2.5]),
     ([[[-1, 0]], [4]], [-1, 0]), ([[[], []], [2, 1]], []))

card('Gradient Buckets', 'Medium',
     'Gradients become ready in order, with sizes in MB. Pack consecutive gradients greedily into buckets of at most cap MB. An oversized gradient gets its own bucket. Return bucket sizes. All sizes are positive.',
     'Flush a nonempty bucket before adding a gradient that would exceed the cap.',
     """
def solve(sizes, cap):
    buckets = []
    used = 0
    for size in sizes:
        if used and used + size > cap:
            buckets.append(used)
            used = 0
        used += size
    if used:
        buckets.append(used)
    return buckets
""", [('> cap', '>= cap'), ('used +=', 'used =')],
     ([[2, 3, 1, 6, 2], 5], [5, 1, 6, 2]), ([[8], 4], [8]),
     ([[], 3], []), ([[1, 2, 3], 4], [3, 3]))

card('Balance Pipeline Stages', 'Hard',
     'Split positive layer costs into k nonempty consecutive stages. Return the smallest possible maximum stage cost. There are at least k layers and k is positive.',
     'Binary search the maximum cost. Greedy packing tells you how many stages a proposed budget needs.',
     """
def solve(costs, k):
    lo, hi = max(costs), sum(costs)
    while lo < hi:
        mid = (lo + hi) // 2
        stages, used = 1, 0
        for cost in costs:
            if used + cost > mid:
                stages += 1
                used = 0
            used += cost
        if stages <= k:
            hi = mid
        else:
            lo = mid + 1
    return lo
""", [('> mid', '>= mid'), ('stages <= k', 'stages < k')],
     ([[7, 2, 5, 10, 8], 2], 18), ([[2, 2, 2], 3], 2),
     ([[1, 2], 1], 3), ([[1, 1, 1, 1], 2], 2))

topic = 'Inference and GPU serving'

card('KV Cache Blocks', 'Easy',
     'Each request stores its tokens in private blocks of size block. Return the total blocks needed. Partial blocks cannot be shared. Lengths are nonnegative and block is positive.',
     'Round up each request independently using integer division.',
     """
def solve(lengths, block):
    total = 0
    for length in lengths:
        total += (length + block - 1) // block
    return total
""", [('block - 1', 'block'), ('total +=', 'total =')],
     ([[1, 7, 8, 9], 8], 5), ([[0, 0], 4], 0), ([[], 4], 0), ([[1, 1], 2], 2))

card('GPU Placement', 'Medium',
     'Allocate jobs in order. Each job goes to the GPU with the least free memory that still fits it, breaking ties by lowest index. Deduct its memory permanently. Return GPU indices or -1 for rejected jobs.',
     'Compare pairs of free memory and index. Reject without changing memory if no pair qualifies.',
     """
def solve(free, jobs):
    choices = []
    for size in jobs:
        fits = [(v, i) for i, v in enumerate(free) if v >= size]
        gpu = min(fits)[1] if fits else -1
        if gpu >= 0:
            free[gpu] -= size
        choices.append(gpu)
    return choices
""", [('min(fits)', 'max(fits)'), ('v >= size', 'v > size')],
     ([[8, 4, 4], [4, 3, 9, 1]], [1, 2, -1, 2]), ([[], [1]], [-1]),
     ([[5], [3, 3, 2]], [0, -1, 0]), ([[1], []], []))

card('Dynamic Batching', 'Medium',
     'Sorted arrival times feed one inference queue. Dispatch when the oldest request has waited delay seconds or the batch reaches size k. Include arrivals exactly at the deadline. Dispatch is instantaneous. Return [dispatch time, batch size] pairs. k is positive.',
     'Start a deadline at the first unbatched arrival. Only full batches can leave early.',
     """
def solve(times, k, delay):
    batches = []
    i = 0
    while i < len(times):
        deadline = times[i] + delay
        j = i + 1
        while j < len(times) and j - i < k and times[j] <= deadline:
            j += 1
        send = times[j - 1] if j - i == k else deadline
        batches.append([send, j - i])
        i = j
    return batches
""", [('<= deadline', '< deadline'), ('j - i == k', 'j - i != k')],
     ([[0, 1, 4, 7, 8], 2, 3], [[1, 2], [7, 2], [11, 1]]),
     ([[0, 0, 0], 2, 0], [[0, 2], [0, 1]]), ([[], 1, 4], []), ([[2, 4], 1, 3], [[2, 1], [4, 1]]))

card('Continuous Decoding', 'Hard',
     'All requests are queued at time zero with positive output lengths. Fill up to k slots in queue order. Each active request produces one token per tick. Immediately refill freed slots for the next tick. Return completion times in request order. k is positive.',
     'A min-heap tracks when each occupied slot next becomes free. Jump directly to completion events.',
     """
def solve(lengths, k):
    import heapq
    busy = []
    finish = []
    for length in lengths:
        start = heapq.heappop(busy) if len(busy) == k else 0
        end = start + length
        heapq.heappush(busy, end)
        finish.append(end)
    return finish
""", [('start + length', 'length'), ('busy, end', 'busy, length')],
     ([[4, 1, 2, 3, 1], 2], [4, 1, 3, 6, 5]), ([[2, 3, 1], 1], [2, 5, 6]),
     ([[], 2], []), ([[1, 1], 4], [1, 1]))
