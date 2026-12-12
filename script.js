
document.addEventListener("DOMContentLoaded", function () {

    // Doctor Search
    const searchInput = document.getElementById("doctorSearch");

    if (searchInput) {
        searchInput.addEventListener("input", function () {

            const searchValue = this.value.toLowerCase();

            const doctors = document.querySelectorAll(
                ".doctor-card-item"
            );

            doctors.forEach(function (doctor) {

                const doctorDetails =
                    doctor.textContent.toLowerCase();

                doctor.style.display =
                    doctorDetails.includes(searchValue)
                        ? ""
                        : "none";
            });
        });
    }

    // Registration Form Validation
    const registerForm =
        document.getElementById("registerForm");

    if (registerForm) {
        registerForm.addEventListener("submit", function (event) {

            const password =
                registerForm.querySelector(
                    'input[name="password"]'
                ).value;

            if (password.length < 8) {
                event.preventDefault();
                alert("Password must contain at least 8 characters.");
            }
        });
    }

});
