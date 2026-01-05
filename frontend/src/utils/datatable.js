import DataTable from "datatables.net-bs5";

export function createDarkDataTable(el, config, opts = { noSearch: false }) {
    return new DataTable(el, {
        pageLength: 25,
        ordering: true,
        responsive: true,

        language: {
            search: "搜尋：",
            lengthMenu: "_MENU_",
            paginate: { previous: "«", next: "»" }
        },

        // ⭐ 如果不要搜尋框 → 用不同 DOM 組合
        dom: opts.noSearch
            ? "t" +                    // 只顯示表格
            "<'datatable-bottom d-flex justify-content-center align-items-center mt-2'" +
            "<'dt-pagination'p> <'dt-length-bottom ms-3'l>>"
            : "<'datatable-top d-flex justify-content-end mb-2' <'dt-search'f> >" +
            "t" +
            "<'datatable-bottom d-flex justify-content-center mt-2' <'dt-pagination'p> <'dt-length-bottom ms-3'l>>",

        ...config
    });
}
