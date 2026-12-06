//! Native triangle stripper matching beta/tools/tristrip.py:stripify() bit-for-bit.

use std::collections::HashMap;

#[inline(always)]
fn canon_edge(a: u32, b: u32) -> (u32, u32) {
    if a < b { (a, b) } else { (b, a) }
}

fn components(tris: &[(u32, u32, u32)]) -> Vec<Vec<(u32, u32, u32)>> {
    let n = tris.len();
    let mut parent: Vec<usize> = (0..n).collect();
    fn find(parent: &mut [usize], mut x: usize) -> usize {
        while parent[x] != x {
            parent[x] = parent[parent[x]];
            x = parent[x];
        }
        x
    }
    let mut seen: HashMap<(u32, u32), usize> = HashMap::with_capacity(n * 3);
    for (k, &(a, b, c)) in tris.iter().enumerate() {
        for e in [canon_edge(a, b), canon_edge(b, c), canon_edge(c, a)] {
            if let Some(&prev) = seen.get(&e) {
                let rk = find(&mut parent, k);
                let rp = find(&mut parent, prev);
                parent[rk] = rp;
            } else {
                seen.insert(e, k);
            }
        }
    }
    // Preserve first-appearance order of component roots (matching Python dict).
    let mut root_to_group: HashMap<usize, usize> = HashMap::new();
    let mut groups: Vec<Vec<(u32, u32, u32)>> = Vec::new();
    for (k, &t) in tris.iter().enumerate() {
        let r = find(&mut parent, k);
        let gi = *root_to_group.entry(r).or_insert_with(|| {
            let idx = groups.len();
            groups.push(Vec::new());
            idx
        });
        groups[gi].push(t);
    }
    groups
}

struct Adj {
    edges: HashMap<(u32, u32), Vec<usize>>,
    adj: Vec<Vec<usize>>,
    deg: Vec<i32>,
}

fn build_adj(tris: &[(u32, u32, u32)]) -> Adj {
    let n = tris.len();
    let mut edges: HashMap<(u32, u32), Vec<usize>> = HashMap::with_capacity(n * 3);
    for (k, &(a, b, c)) in tris.iter().enumerate() {
        for e in [canon_edge(a, b), canon_edge(b, c), canon_edge(c, a)] {
            edges.entry(e).or_default().push(k);
        }
    }
    let mut adj = vec![Vec::new(); n];
    let mut deg = vec![0i32; n];
    for lst in edges.values() {
        if lst.len() == 2 {
            let u = lst[0];
            let v = lst[1];
            adj[u].push(v);
            adj[v].push(u);
            deg[u] += 1;
            deg[v] += 1;
        } else if lst.len() > 2 {
            for &u in lst {
                for &v in lst {
                    if u != v {
                        adj[u].push(v);
                        deg[u] += 1;
                    }
                }
            }
        }
    }
    Adj { edges, adj, deg }
}

fn take_min(
    edges: &HashMap<(u32, u32), Vec<usize>>,
    used: &[bool],
    deg: &[i32],
    a: u32,
    b: u32,
) -> (Option<usize>, i32) {
    let Some(lst) = edges.get(&canon_edge(a, b)) else {
        return (None, 4);
    };
    let mut best: Option<usize> = None;
    let mut score: i32 = 4;
    for &m in lst {
        if !used[m] {
            let s = deg[m];
            if s < score {
                best = Some(m);
                score = s;
            }
        }
    }
    (best, score)
}

fn mark(m: usize, used: &mut [bool], adj: &[Vec<usize>], deg: &mut [i32]) {
    used[m] = true;
    for &nb in &adj[m] {
        deg[nb] -= 1;
    }
}

fn run_turning(tris: &[(u32, u32, u32)], adj_data: &Adj, thin: bool) -> Vec<Vec<u32>> {
    let n = tris.len();
    let mut deg = adj_data.deg.clone();
    let mut used = vec![false; n];

    let mut order: Vec<usize> = (0..n).collect();
    order.sort_by_key(|&k| deg[k]);

    let mut pieces: Vec<Vec<u32>> = Vec::new();
    for k in order {
        if used[k] {
            continue;
        }
        mark(k, &mut used, &adj_data.adj, &mut deg);
        let (a, b, c) = tris[k];
        let rots = [(a, b, c), (b, c, a), (c, a, b)];
        let (mut x, mut y, mut z) = rots[2];
        for &(rx, ry, rz) in &rots {
            if take_min(&adj_data.edges, &used, &deg, ry, rz).0.is_some() {
                x = rx;
                y = ry;
                z = rz;
                break;
            }
        }
        let mut seq = vec![x, y, z];
        for pass in 0..2 {
            if pass == 1 {
                seq.reverse();
            }
            loop {
                let len = seq.len();
                let (sa, sb, sc) = (seq[len - 3], seq[len - 2], seq[len - 1]);
                let (ahead, s1) = take_min(&adj_data.edges, &used, &deg, sb, sc);
                let (aside, s2) = take_min(&adj_data.edges, &used, &deg, sa, sc);
                if ahead.is_none() && aside.is_none() {
                    break;
                }
                let (m, ea, eb) = if ahead.is_none() || (thin && aside.is_some() && s2 < s1) {
                    if seq.len() == 3 {
                        seq[0] = sb;
                        seq[1] = sa;
                    } else {
                        seq.insert(len - 1, sa);
                    }
                    let l2 = seq.len();
                    (aside.unwrap(), seq[l2 - 2], seq[l2 - 1])
                } else {
                    (ahead.unwrap(), sb, sc)
                };
                mark(m, &mut used, &adj_data.adj, &mut deg);
                let (t0, t1, t2) = tris[m];
                let nv = if t0 != ea && t0 != eb {
                    t0
                } else if t1 != ea && t1 != eb {
                    t1
                } else {
                    t2
                };
                seq.push(nv);
            }
        }
        pieces.push(seq);
    }
    pieces
}

fn run_plain(tris: &[(u32, u32, u32)], adj_data: &Adj) -> Vec<Vec<u32>> {
    let n = tris.len();
    let mut deg = adj_data.deg.clone();
    let mut used = vec![false; n];

    let mut order: Vec<usize> = (0..n).collect();
    order.sort_by_key(|&k| deg[k]);

    let mut pieces: Vec<Vec<u32>> = Vec::new();
    for k in order {
        if used[k] {
            continue;
        }
        mark(k, &mut used, &adj_data.adj, &mut deg);
        let (a, b, c) = tris[k];
        let rots = [(a, b, c), (b, c, a), (c, a, b)];
        let (mut x, mut y, mut z) = rots[2];
        for &(rx, ry, rz) in &rots {
            if take_min(&adj_data.edges, &used, &deg, ry, rz).0.is_some() {
                x = rx;
                y = ry;
                z = rz;
                break;
            }
        }
        let mut seq = vec![x, y, z];
        for pass in 0..2 {
            if pass == 1 {
                seq.reverse();
            }
            loop {
                let len = seq.len();
                let (sb, sc) = (seq[len - 2], seq[len - 1]);
                let Some(m) = take_min(&adj_data.edges, &used, &deg, sb, sc).0 else {
                    break;
                };
                mark(m, &mut used, &adj_data.adj, &mut deg);
                let (t0, t1, t2) = tris[m];
                let nv = if t0 != sb && t0 != sc {
                    t0
                } else if t1 != sb && t1 != sc {
                    t1
                } else {
                    t2
                };
                seq.push(nv);
            }
        }
        pieces.push(seq);
    }
    pieces
}

fn cost(pieces: &[Vec<u32>]) -> usize {
    pieces.iter().map(|p| p.len() + 2).sum()
}

pub fn stripify(tris: &[(u32, u32, u32)]) -> Vec<Vec<u32>> {
    let clean: Vec<(u32, u32, u32)> = tris
        .iter()
        .copied()
        .filter(|&(a, b, c)| a != b && b != c && a != c)
        .collect();
    if clean.is_empty() {
        return Vec::new();
    }
    let mut pieces: Vec<Vec<u32>> = Vec::new();
    for group in components(&clean) {
        let adj = build_adj(&group);
        let mut best = run_plain(&group, &adj);
        let mut best_cost = cost(&best);
        if !(best.len() == 1 && best[0].len() == group.len() + 2) {
            for thin in [false, true] {
                let got = run_turning(&group, &adj, thin);
                let gc = cost(&got);
                if gc < best_cost {
                    best = got;
                    best_cost = gc;
                    if best.len() == 1 && best[0].len() == group.len() + 2 {
                        break;
                    }
                }
            }
        }
        pieces.extend(best);
    }
    pieces
}
