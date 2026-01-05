export function buildPagination({ page, size, totalElements }) {
    const totalPages = Math.max(1, Math.ceil(totalElements / size));

    return {
        page,
        size,
        totalElements,
        totalPages,
        hasNext: page < totalPages,
        hasPrevious: page > 1
    };
}
