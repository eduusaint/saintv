// Configuração
let currentPlan = {
    name: "",
    price: 0
};
let paymentCheckInterval = null;

// Elementos
const modal = document.getElementById("checkoutModal");
const planDisplay = document.getElementById("selectedPlanDisplay");
const totalDisplay = document.getElementById("totalDisplay");
const form = document.getElementById("checkoutForm");
const pixResult = document.getElementById("pixResult");
const pixQrImage = document.getElementById("pixQrImage");
const pixCopiaCola = document.getElementById("pixCopiaCola");

// Funções
function selectPlan(name, price) {
    currentPlan = { name, price };

    // Atualiza Modal
    planDisplay.textContent = `Plano Selecionado: ${name}`;
    totalDisplay.textContent = `R$ ${price.toFixed(2).replace('.', ',')}`;

    // Mostra Modal
    modal.classList.remove("hidden");

    // Reset form
    pixResult.classList.add("hidden");
    form.classList.remove("hidden");

    // Para polling anterior se houver
    if (paymentCheckInterval) clearInterval(paymentCheckInterval);
}

function closeModal() {
    modal.classList.add("hidden");
    if (paymentCheckInterval) clearInterval(paymentCheckInterval);
}

async function generatePix(e) {
    e.preventDefault();

    const clientName = document.getElementById("name").value;
    const whatsapp = document.getElementById("whatsapp").value;
    const btnPay = document.querySelector(".btn-pay");

    if (!clientName || !whatsapp) return;

    // Loading State
    btnPay.innerHTML = '<i class="fa-solid fa-spinner fa-spin"></i> Gerando PIX...';
    btnPay.disabled = true;

    try {
        // Chamada ao Backend (Mercado Pago)
        const response = await fetch("/api/create_pix", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                price: currentPlan.price,
                description: `SainTV - ${currentPlan.name}`,
                email: "cliente@saintv.com.br" // Email genérico se não coletado
            })
        });

        const data = await response.json();

        if (data.error) {
            alert("Erro ao gerar PIX: " + JSON.stringify(data));
            btnPay.innerHTML = 'Tentar Novamente';
            btnPay.disabled = false;
            return;
        }

        // Sucesso: Mostrar PIX Real do Mercado Pago
        pixQrImage.src = `data:image/jpeg;base64,${data.qr_code_base64}`;
        pixCopiaCola.value = data.qr_code;

        // Configurar Botão de Comprovante (Backup)
        const msg = `Olá! Sou *${clientName}* (${whatsapp}).\nFiz o pagamento do plano *${currentPlan.name}* (R$ ${currentPlan.price},00).\nSegue o comprovante (ID: ${data.id}):`;
        const waLink = `https://wa.me/5591984565451?text=${encodeURIComponent(msg)}`;
        document.getElementById("btnSendProof").href = waLink;

        // UI Updates
        form.classList.add("hidden");
        pixResult.classList.remove("hidden");

        // Iniciar Monitoramento de Pagamento (Polling)
        startPaymentCheck(data.id);

    } catch (error) {
        console.error(error);
        alert("Erro de conexão com o servidor. Verifique se o backend está rodando.");
        btnPay.innerHTML = 'Gerar PIX';
        btnPay.disabled = false;
    }
}

function startPaymentCheck(paymentId) {
    const statusMsg = document.querySelector(".instruction");
    statusMsg.innerHTML = '<i class="fa-solid fa-sync fa-spin"></i> Aguardando pagamento...';

    paymentCheckInterval = setInterval(async () => {
        try {
            const res = await fetch(`/api/check_status/${paymentId}`);
            const statusData = await res.json();

            if (statusData.status === "approved") {
                clearInterval(paymentCheckInterval);
                showSuccessScreen();
            }
        } catch (e) {
            console.error("Erro no polling", e);
        }
    }, 5000); // Checa a cada 5s
}

function showSuccessScreen() {
    pixResult.innerHTML = `
        <div class="success-screen">
            <i class="fa-solid fa-circle-check" style="font-size: 4rem; color: #2ecc71;"></i>
            <h2>Pagamento Confirmado!</h2>
            <p>Seu acesso foi liberado.</p>
            <a href="https://wa.me/5591984565451?text=Pagamento%20Confirmado%20via%20Site!" class="btn-whatsapp">
                <i class="fa-brands fa-whatsapp"></i> Falar com Suporte
            </a>
        </div>
    `;
}

function copyPix() {
    const copyText = document.getElementById("pixCopiaCola");
    copyText.select();
    copyText.setSelectionRange(0, 99999);
    navigator.clipboard.writeText(copyText.value);

    alert("Código PIX copiado!");
}

// Fechar modal ao clicar fora
modal.addEventListener("click", (e) => {
    if (e.target === modal) closeModal();
});
