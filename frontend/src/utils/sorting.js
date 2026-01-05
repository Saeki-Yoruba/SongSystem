export function applySort(rows, sortKey, sortDir) {
    if (!sortKey || !sortDir) return [...rows];

    return [...rows].sort((a, b) => {
        let x = a[sortKey];
        let y = b[sortKey];

        // 年代 null → 當作最小值（例如 0）
        if (sortKey === "year") {
            x = x ?? 0;
            y = y ?? 0;
        }

        // 時長特例
        if (sortKey === "duration_sec") {
            x = Number(x);
            y = Number(y);
        }

        if (sortDir === "asc") return x > y ? 1 : -1;
        return x < y ? 1 : -1;
    });
}
