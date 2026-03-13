// Show selected file names

document.addEventListener("DOMContentLoaded", function () {

    const inputs = document.querySelectorAll("input[type='file']");

    inputs.forEach(input => {

        input.addEventListener("change", function () {

            if (this.files.length > 0) {
                alert("Selected file: " + this.files[0].name);
            }

        });

    });

});


// Simple form validation

function validateForm() {

    const syllabus = document.querySelector("input[name='syllabus']").files.length;
    const notes = document.querySelector("input[name='notes']").files.length;
    const papers = document.querySelector("input[name='papers']").files.length;

    if (syllabus === 0 || notes === 0 || papers === 0) {

        alert("Please upload all required files!");
        return false;
    }

    return true;
}