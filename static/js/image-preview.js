// static/js/image-preview.js
// Προεπισκόπηση πριν την αποθήκευση: ίδια περικοπή με το sitecontent/images.py
(() => {
    "use strict";
    const FOCUS = {
        center: [0.5, 0.5], top: [0.5, 0], bottom: [0.5, 1], left: [0, 0.5], right: [1, 0.5],
    };
    const byId = (id) => document.getElementById(id);
    const input = byId("id_image");
    const canvas = byId("preview-canvas");
    const options = byId("focus-options");
    if (!input || !canvas || !options) return;

    const radios = [...options.querySelectorAll("input[type=radio]")];
    const show = (element, visible) => element.classList.toggle("d-none", !visible);
    let photo = null;

    // Πλατιά φωτογραφία: κόβεται στα πλάγια. Ψηλή: κόβεται πάνω-κάτω. Ίδια αναλογία: δεν κόβεται.
    const usefulChoices = () => {
        const ratio = (photo.width / photo.height) / (canvas.width / canvas.height);
        if (ratio > 1.01) return ["left", "center", "right"];
        if (ratio < 0.99) return ["top", "center", "bottom"];
        return [];
    };

    const draw = () => {
        const scale = Math.max(canvas.width / photo.width, canvas.height / photo.height);
        const width = canvas.width / scale;
        const height = canvas.height / scale;
        const [x, y] = FOCUS[radios.find((radio) => radio.checked).value];
        canvas.getContext("2d").drawImage(
            photo, (photo.width - width) * x, (photo.height - height) * y, width, height,
            0, 0, canvas.width, canvas.height
        );
    };

    const refresh = () => {
        const hasPhoto = Boolean(photo);
        const tooSmall = hasPhoto && (photo.width < canvas.width || photo.height < canvas.height);
        const choices = hasPhoto && !tooSmall ? usefulChoices() : [];

        radios.forEach((radio) => {
            radio.checked = radio.value === "center";
            show(options.querySelector(`label[for="${radio.id}"]`), choices.includes(radio.value));
        });
        show(options, choices.length > 0);
        show(byId("preview-small"), tooSmall);
        byId("save-button").disabled = tooSmall;
        show(canvas, hasPhoto);
        show(byId("preview-current"), !hasPhoto);
        show(byId("title-preview"), hasPhoto);
        show(byId("title-current"), !hasPhoto);
        if (hasPhoto) draw();
    };

    input.addEventListener("change", async () => {
        const [file] = input.files;
        try {
            photo = file ? await createImageBitmap(file) : null;
        } catch {
            photo = null;       // δεν είναι φωτογραφία - το λάθος το δείχνει ο server
        }
        refresh();
    });
    radios.forEach((radio) => radio.addEventListener("change", draw));
})();