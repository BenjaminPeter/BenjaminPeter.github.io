"""Continuous-time symmetric island coalescent with a single ancestral deme."""
import numpy as np
from numba import njit


@njit(cache=True)
def island_genotypes(seed, sample_counts, size, ancestral_size, migrants, split, rates):
    np.random.seed(seed)
    num_demes = len(sample_counts)
    copies = 2 * sample_counts.sum()
    leaves = np.repeat(np.arange(num_demes), 2 * sample_counts)
    genotypes = np.empty((len(rates), copies), dtype=np.int64)
    for locus, mutation_rate in enumerate(rates):
        counts = 2 * sample_counts.copy()
        population = leaves.copy()
        lineages = np.arange(copies)
        total_pairs = (counts * (counts - 1)).sum() // 2
        parent = np.empty(2 * copies - 2, dtype=np.int64)
        times = np.zeros(2 * copies - 1)
        elapsed = 0.0
        active = copies
        next_node = copies

        while active > 1 and elapsed < split:
            migration_rate = active * migrants / size
            total_rate = migration_rate + total_pairs / size
            elapsed += np.random.exponential(1 / total_rate)
            if elapsed >= split:
                break
            if np.random.random() * total_rate < migration_rate:
                lineage = np.random.randint(active)
                source = population[lineage]
                destination = np.random.randint(num_demes - 1)
                if destination >= source:
                    destination += 1
                counts[source] -= 1
                total_pairs += counts[destination] - counts[source]
                counts[destination] += 1
                population[lineage] = destination
                continue

            rank = np.random.randint(total_pairs)
            deme = 0
            deme_pairs = counts[deme] * (counts[deme] - 1) // 2
            while rank >= deme_pairs:
                rank -= deme_pairs
                deme += 1
                deme_pairs = counts[deme] * (counts[deme] - 1) // 2
            first_rank = np.random.randint(counts[deme])
            second_rank = np.random.randint(counts[deme] - 1)
            if second_rank >= first_rank:
                second_rank += 1
            local_rank = 0
            first, second = -1, -1
            for index in range(active):
                if population[index] == deme:
                    if local_rank == first_rank:
                        first = index
                    if local_rank == second_rank:
                        second = index
                    local_rank += 1
            if first > second:
                first, second = second, first
            parent[lineages[first]] = next_node
            parent[lineages[second]] = next_node
            times[next_node] = elapsed
            lineages[first] = next_node
            active -= 1
            lineages[second] = lineages[active]
            population[second] = population[active]
            counts[deme] -= 1
            total_pairs -= counts[deme]
            next_node += 1

        elapsed = split
        while active > 1:
            elapsed += np.random.exponential(2 * ancestral_size / (active * (active - 1)))
            first = np.random.randint(active)
            second = np.random.randint(active - 1)
            if second >= first:
                second += 1
            if first > second:
                first, second = second, first
            parent[lineages[first]] = next_node
            parent[lineages[second]] = next_node
            times[next_node] = elapsed
            lineages[first] = next_node
            active -= 1
            lineages[second] = lineages[active]
            next_node += 1

        repeats = np.zeros(2 * copies - 1, dtype=np.int64)
        for child in range(2 * copies - 3, -1, -1):
            ancestor = parent[child]
            intensity = (times[ancestor] - times[child]) * mutation_rate / 2
            repeats[child] = (repeats[ancestor] + np.random.poisson(intensity)
                              - np.random.poisson(intensity))
        genotypes[locus] = repeats[:copies]
    return genotypes.reshape(len(rates), copies // 2, 2)
