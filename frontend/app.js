// BLANKET RUN - Main Dashboard Application
// Frontend integration with AWS Lambda APIs

// 1. Configuration

// Local SAM API endpoint. Update this URL after backend deployment.
const API_BASE_URL = "http://127.0.0.1:3000";

// API endpoints.
const API = {
    bundles: `${API_BASE_URL}/bundles`,
    claims: `${API_BASE_URL}/claims`,
    shelterRequests: `${API_BASE_URL}/shelter-requests`
};

// 2. DOM Elements

const elements = {
    currentDate: document.getElementById("current-date"),

    availableCount: document.getElementById("available-count"),
    claimedCount: document.getElementById("claimed-count"),
    requestCount: document.getElementById("request-count"),
    communityCount: document.getElementById("community-count"),

    bundlesContainer: document.getElementById("bundles-container"),
    bundlesMessage: document.getElementById("bundles-message"),
    refreshBundles: document.getElementById("refresh-bundles"),

    shelterRequestsContainer:
        document.getElementById("shelter-requests-container"),

    shelterRequestForm:
        document.getElementById("shelter-request-form"),
    shelterName: document.getElementById("shelter-name"),
    itemType: document.getElementById("item-type"),
    quantityNeeded: document.getElementById("quantity-needed"),
    shelterFormMessage:
        document.getElementById("shelter-form-message"),

    recentClaimsContainer:
        document.getElementById("recent-claims-container"),

    claimModal: document.getElementById("claim-modal"),
    closeClaimModal: document.getElementById("close-claim-modal"),
    claimForm: document.getElementById("claim-form"),
    claimBundleId: document.getElementById("claim-bundle-id"),
    volunteerName: document.getElementById("volunteer-name"),
    pickupTime: document.getElementById("pickup-time"),
    claimFormMessage: document.getElementById("claim-form-message")
};

// 3. Application State

const state = {
    bundles: [],
    shelterRequests: [],
    claims: [],
    isLoading: false
};

// 4. General Helper Functions

// Escape dynamic text before inserting it into HTML.
function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, character => {
        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        };

        return entities[character];
    });
}

// Format dates for dashboard display.
function formatDate(value) {
    if (!value) {
        return "Date unavailable";
    }

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) {
        return escapeHTML(value);
    }

    return date.toLocaleDateString("en-IN", {
        day: "numeric",
        month: "short",
        year: "numeric"
    });
}

// Display status messages.
function showMessage(element, message, type = "info") {
    if (!element) return;

    element.textContent = message;
    element.className = `message-area ${type}`;
}

// Clear status messages.
function clearMessage(element) {
    if (!element) return;

    element.textContent = "";
    element.className = "message-area";
}

// Extract data from the API response.
function extractData(response) {
    if (Array.isArray(response)) {
        return response;
    }

    if (Array.isArray(response?.data)) {
        return response.data;
    }

    if (Array.isArray(response?.items)) {
        return response.items;
    }

    if (Array.isArray(response?.bundles)) {
        return response.bundles;
    }

    if (Array.isArray(response?.claims)) {
        return response.claims;
    }

    if (Array.isArray(response?.shelterRequests)) {
        return response.shelterRequests;
    }

    return [];
}

// Convert DynamoDB numeric values or regular numbers.
function getNumber(value) {
    if (typeof value === "object" && value !== null) {
        value = value.N ?? value.value;
    }

    const number = Number(value);

    return Number.isFinite(number) ? number : 0;
}

// Normalize status values.
function normalizeStatus(value) {
    return String(value ?? "").trim().toLowerCase();
}

// 5. API Request Handler

async function apiRequest(url, options = {}) {
    let response;

    try {
        response = await fetch(url, {
            ...options,
            headers: {
                "Content-Type": "application/json",
                ...options.headers
            }
        });
    } catch (error) {
        throw new Error(
            "Unable to connect to the server. Please check that the backend API is running."
        );
    }

    let result;

    try {
        result = await response.json();
    } catch (error) {
        const parseError = new Error(
            "The server returned an invalid response."
        );

        parseError.status = response.status;

        throw parseError;
    }

    // Preserve HTTP status codes for proper error handling.
    if (!response.ok) {
        const error = new Error(
            result?.error ||
            result?.message ||
            `Request failed with status ${response.status}.`
        );

        error.status = response.status;

        throw error;
    }

    return result;
}

// 6. Load Dashboard Data

async function loadDashboard() {
    if (state.isLoading) return;

    state.isLoading = true;

    if (elements.refreshBundles) {
        elements.refreshBundles.disabled = true;
        elements.refreshBundles.textContent = "Refreshing...";
    }

    if (elements.bundlesContainer) {
        elements.bundlesContainer.innerHTML =
            '<p class="loading-message">Loading available bundles...</p>';
    }

    // Execute API requests one at a time.
    const loadSequentially = async endpoint => {
        try {
            const value = await apiRequest(endpoint);

            return {
                status: "fulfilled",
                value
            };
        } catch (reason) {
            return {
                status: "rejected",
                reason
            };
        }
    };

    try {
        // Load all bundles first.
        const bundleResult = await loadSequentially(API.bundles);

        if (bundleResult.status === "fulfilled") {
            state.bundles = extractData(bundleResult.value);
            renderBundles();
        } else {
            state.bundles = [];
            renderBundlesError(bundleResult.reason.message);
        }

        // Load shelter requests after bundles finish.
        const shelterResult = await loadSequentially(
            API.shelterRequests
        );

        if (shelterResult.status === "fulfilled") {
            state.shelterRequests = extractData(shelterResult.value);
            renderShelterRequests();
        } else {
            state.shelterRequests = [];
            renderShelterRequestsError(
                shelterResult.reason.message
            );
        }

        // Load recent claims after shelter requests finish.
        const claimResult = await loadSequentially(API.claims);

        if (claimResult.status === "fulfilled") {
            state.claims = extractData(claimResult.value);
            renderRecentClaims();
        } else {
            state.claims = [];
            renderClaimsError(claimResult.reason.message);
        }

        // Update statistics after all requests finish.
        updateStatistics();

        const results = [
            bundleResult,
            shelterResult,
            claimResult
        ];

        const failedCount = results.filter(
            result => result.status === "rejected"
        ).length;

        if (failedCount === 3) {
            showMessage(
                elements.bundlesMessage,
                "Unable to load dashboard data. Check that the backend is running.",
                "error"
            );
        }

    } finally {
        state.isLoading = false;

        if (elements.refreshBundles) {
            elements.refreshBundles.disabled = false;
            elements.refreshBundles.textContent = "Refresh";
        }
    }
}

// 7. Dashboard Statistics

function updateStatistics() {
    // Count available bundles.
    const available = state.bundles.filter(
        bundle => normalizeStatus(bundle.status) === "available"
    ).length;

    // Count claimed bundles using the complete bundle list.
    const claimed = state.bundles.filter(
        bundle => normalizeStatus(bundle.status) === "claimed"
    ).length;

    const requests = state.shelterRequests.length;

    // Count unique volunteers in the recent claims list.
    const volunteers = new Set(
        state.claims
            .map(claim => claim.volunteerName)
            .filter(Boolean)
    ).size;

    if (elements.availableCount) {
        elements.availableCount.textContent = available;
    }

    if (elements.claimedCount) {
        elements.claimedCount.textContent = claimed;
    }

    if (elements.requestCount) {
        elements.requestCount.textContent = requests;
    }

    if (elements.communityCount) {
        elements.communityCount.textContent = volunteers;
    }
}

// 8. Available Bundles

function renderBundles() {
    const container = elements.bundlesContainer;

    if (!container) return;

    clearMessage(elements.bundlesMessage);

    // Display only currently available bundles.
    const availableBundles = state.bundles.filter(
        bundle => normalizeStatus(bundle.status) === "available"
    );

    if (availableBundles.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <h3>No available bundles</h3>
                <p>New donation bundles will appear here when available.</p>
            </div>
        `;
        return;
    }

    // Group bundles by collection point.
    const groupedBundles = {};

    availableBundles.forEach(bundle => {
        const point = bundle.collectionPoint || "Other Locations";

        if (!groupedBundles[point]) {
            groupedBundles[point] = [];
        }

        groupedBundles[point].push(bundle);
    });

    // Render collection groups.
    container.innerHTML = Object.entries(groupedBundles)
        .map(([location, bundles]) => `
            <div class="collection-group">
                <div class="collection-heading">
                    <h3>${escapeHTML(location)}</h3>
                    <span>${bundles.length} bundle(s)</span>
                </div>

                <div class="collection-bundles">
                    ${bundles.map(createBundleCard).join("")}
                </div>
            </div>
        `)
        .join("");

    // Attach claim button events.
    container.querySelectorAll("[data-claim-bundle]").forEach(button => {
        button.addEventListener("click", () => {
            openClaimModal(button.dataset.claimBundle);
        });
    });
}

// Create an individual bundle card.
function createBundleCard(bundle) {
    const bundleId = escapeHTML(bundle.bundleId);
    const itemType = escapeHTML(bundle.itemType || "Donation");

    const location = escapeHTML(
        bundle.collectionPoint || "Location unavailable"
    );

    const quantity = getNumber(bundle.quantity);

    const itemIcons = {
        Blankets: "🛏️",
        "Winter Jackets": "🧥",
        Bedsheets: "🛌"
    };

    const icon = itemIcons[bundle.itemType] || "📦";

    return `
        <article class="bundle-card">
            <div class="bundle-card-header">
                <span class="bundle-icon">${icon}</span>
                <span class="bundle-status">Available</span>
            </div>

            <div class="bundle-card-content">
                <h3>${itemType}</h3>

                <p class="bundle-location">
                    📍 ${location}
                </p>

                <p class="bundle-quantity">
                    <strong>${quantity}</strong> items available
                </p>
            </div>

            <button
                type="button"
                class="claim-button"
                data-claim-bundle="${bundleId}"
            >
                Claim Bundle
            </button>
        </article>
    `;
}

// Display bundle loading errors.
function renderBundlesError(message) {
    if (!elements.bundlesContainer) return;

    elements.bundlesContainer.innerHTML = `
        <div class="empty-state error-state">
            <h3>Unable to load bundles</h3>
            <p>${escapeHTML(message)}</p>
        </div>
    `;
}

// 9. Claim Modal

function openClaimModal(bundleId) {
    const bundle = state.bundles.find(
        item => String(item.bundleId) === String(bundleId)
    );

    if (
        !bundle ||
        normalizeStatus(bundle.status) !== "available" ||
        !elements.claimModal
    ) {
        return;
    }

    elements.claimForm?.reset();

    // Set the selected bundle ID after resetting the form.
    if (elements.claimBundleId) {
        elements.claimBundleId.value = bundleId;
    }

    clearMessage(elements.claimFormMessage);

    elements.claimModal.classList.remove("hidden");
    document.body.classList.add("modal-open");

    elements.volunteerName?.focus();
}

// Close the claim modal.
function closeClaimModal() {
    if (!elements.claimModal) return;

    elements.claimModal.classList.add("hidden");
    document.body.classList.remove("modal-open");

    elements.claimForm?.reset();

    clearMessage(elements.claimFormMessage);
}

// 10. Submit Bundle Claim

async function submitClaim(event) {
    event.preventDefault();

    const bundleId = elements.claimBundleId?.value;
    const volunteerName = elements.volunteerName?.value.trim();
    const pickupTime = elements.pickupTime?.value.trim();

    clearMessage(elements.claimFormMessage);

    // Validate required fields.
    if (!bundleId || !volunteerName || !pickupTime) {
        showMessage(
            elements.claimFormMessage,
            "Please complete all required fields.",
            "error"
        );
        return;
    }

    // Prevent claiming an unavailable bundle from stale UI.
    const selectedBundle = state.bundles.find(
        bundle => String(bundle.bundleId) === String(bundleId)
    );

    if (
        !selectedBundle ||
        normalizeStatus(selectedBundle.status) !== "available"
    ) {
        showMessage(
            elements.claimFormMessage,
            "This bundle is no longer available. Please refresh and choose another bundle.",
            "error"
        );

        await loadDashboard();
        return;
    }

    const submitButton = elements.claimForm?.querySelector(
        'button[type="submit"]'
    );

    const originalText = submitButton?.textContent;

    if (submitButton) {
        submitButton.disabled = true;
        submitButton.textContent = "Submitting...";
    }

    try {
        await apiRequest(
            `${API.bundles}/${encodeURIComponent(bundleId)}/claim`,
            {
                method: "POST",
                body: JSON.stringify({
                    volunteerName,
                    pickupTime
                })
            }
        );

        showMessage(
            elements.claimFormMessage,
            "Bundle claimed successfully!",
            "success"
        );

        // Refresh dashboard data after a successful claim.
        await loadDashboard();

        // Close the modal after displaying the success message.
        window.setTimeout(closeClaimModal, 1200);

    } catch (error) {
        const message = error.status === 409
            ? "This bundle has already been claimed. Please choose another bundle."
            : error.message;

        showMessage(
            elements.claimFormMessage,
            message,
            "error"
        );

        // Refresh dashboard data after a claim conflict.
        if (error.status === 409) {
            await loadDashboard();
        }

    } finally {
        if (submitButton) {
            submitButton.disabled = false;
            submitButton.textContent = originalText || "Submit Claim";
        }
    }
}

// 11. Shelter Requests

function renderShelterRequests() {
    const container = elements.shelterRequestsContainer;

    if (!container) return;

    if (state.shelterRequests.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <p>No shelter requests available right now.</p>
            </div>
        `;
        return;
    }

    container.innerHTML = state.shelterRequests
        .map(request => `
            <div class="shelter-request-card">
                <div class="shelter-request-info">
                    <h4>${escapeHTML(request.shelterName)}</h4>

                    <p>${escapeHTML(request.itemType)}</p>

                    <span>
                        Requested: ${getNumber(request.quantityNeeded)} items
                    </span>
                </div>

                <div class="shelter-request-date">
                    ${formatDate(request.createdAt)}
                </div>
            </div>
        `)
        .join("");
}

// Display shelter request loading errors.
function renderShelterRequestsError(message) {
    if (!elements.shelterRequestsContainer) return;

    elements.shelterRequestsContainer.innerHTML = `
        <div class="empty-state error-state">
            <p>${escapeHTML(message)}</p>
        </div>
    `;
}

// 12. Submit Shelter Request

async function submitShelterRequest(event) {
    event.preventDefault();

    const shelterName = elements.shelterName?.value.trim();
    const itemType = elements.itemType?.value;
    const quantityNeeded = Number(
        elements.quantityNeeded?.value
    );

    clearMessage(elements.shelterFormMessage);

    // Validate required fields.
    if (!shelterName || !itemType || !elements.quantityNeeded?.value) {
        showMessage(
            elements.shelterFormMessage,
            "Please complete all required fields.",
            "error"
        );
        return;
    }

    // Quantity must be a positive whole number.
    if (
        !Number.isSafeInteger(quantityNeeded) ||
        quantityNeeded <= 0
    ) {
        showMessage(
            elements.shelterFormMessage,
            "Quantity must be a positive whole number.",
            "error"
        );
        return;
    }

    const submitButton = elements.shelterRequestForm?.querySelector(
        'button[type="submit"]'
    );

    const originalText = submitButton?.textContent;

    if (submitButton) {
        submitButton.disabled = true;
        submitButton.textContent = "Submitting...";
    }

    try {
        await apiRequest(API.shelterRequests, {
            method: "POST",
            body: JSON.stringify({
                shelterName,
                itemType,
                quantityNeeded
            })
        });

        showMessage(
            elements.shelterFormMessage,
            "Shelter request submitted successfully!",
            "success"
        );

        elements.shelterRequestForm?.reset();

        // Refresh dashboard data after successful submission.
        await loadDashboard();

    } catch (error) {
        showMessage(
            elements.shelterFormMessage,
            error.message,
            "error"
        );

    } finally {
        if (submitButton) {
            submitButton.disabled = false;
            submitButton.textContent = originalText || "Submit Request";
        }
    }
}

// 13. Recent Claims

function renderRecentClaims() {
    const container = elements.recentClaimsContainer;

    if (!container) return;

    if (state.claims.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <p>No volunteer claims yet.</p>
            </div>
        `;
        return;
    }

    // Sort claims by newest first.
    const sortedClaims = [...state.claims].sort(
        (a, b) =>
            new Date(b.createdAt || 0) -
            new Date(a.createdAt || 0)
    );

    container.innerHTML = sortedClaims
        .slice(0, 10)
        .map(claim => `
            <div class="activity-item">
                <div class="activity-icon">🤝</div>

                <div class="activity-details">
                    <h4>${escapeHTML(claim.volunteerName)}</h4>

                    <p>
                        Claimed bundle
                        ${escapeHTML(claim.bundleId)}
                    </p>

                    <span>${formatDate(claim.createdAt)}</span>
                </div>
            </div>
        `)
        .join("");
}

// Display recent claims loading errors.
function renderClaimsError(message) {
    if (!elements.recentClaimsContainer) return;

    elements.recentClaimsContainer.innerHTML = `
        <div class="empty-state error-state">
            <p>${escapeHTML(message)}</p>
        </div>
    `;
}

// 14. Event Listeners

// Refresh dashboard.
elements.refreshBundles?.addEventListener(
    "click",
    loadDashboard
);

// Submit shelter request.
elements.shelterRequestForm?.addEventListener(
    "submit",
    submitShelterRequest
);

// Submit volunteer claim.
elements.claimForm?.addEventListener(
    "submit",
    submitClaim
);

// Close claim modal.
elements.closeClaimModal?.addEventListener(
    "click",
    closeClaimModal
);

// Close modal when clicking outside it.
elements.claimModal?.addEventListener("click", event => {
    if (event.target === elements.claimModal) {
        closeClaimModal();
    }
});

// Close modal with Escape key.
document.addEventListener("keydown", event => {
    if (
        event.key === "Escape" &&
        elements.claimModal &&
        !elements.claimModal.classList.contains("hidden")
    ) {
        closeClaimModal();
    }
});

// 15. Dashboard Initialization

function initializeDashboard() {
    // Display current date.
    if (elements.currentDate) {
        elements.currentDate.textContent =
            new Date().toLocaleDateString("en-IN", {
                weekday: "long",
                day: "numeric",
                month: "long",
                year: "numeric"
            });
    }

    // Load dashboard information.
    loadDashboard();
}

// Start application after HTML has loaded.
if (document.readyState === "loading") {
    document.addEventListener(
        "DOMContentLoaded",
        initializeDashboard
    );
} else {
    initializeDashboard();
}
