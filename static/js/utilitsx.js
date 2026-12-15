/* UTILITSX 2.0 - MIROUTE */

'use strict';

const UtilitsX = {

    init() {
        this.initIcons();
        console.info('[UtilitsX] Interface inicializada.');
    },

    initIcons() {
        if (typeof window.lucide?.createIcons === 'function') {
            window.lucide.createIcons();
        } else {
            console.warn('[UtilitsX] Lucide indisponivel.');
        }
    }

};

document.addEventListener('DOMContentLoaded', () => {
    UtilitsX.init();
});

