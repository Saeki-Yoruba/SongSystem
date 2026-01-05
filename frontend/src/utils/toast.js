import Swal from "sweetalert2";

export function showToast(message, icon = "success") {
    Swal.fire({
        toast: true,
        position: "top-start",
        icon,
        title: message,
        showConfirmButton: false,
        timer: 1800,
        timerProgressBar: true
    });
}
