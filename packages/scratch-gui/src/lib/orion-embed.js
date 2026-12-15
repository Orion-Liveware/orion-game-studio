// Orion Game Studio runs inside Orion's lesson tool when its address has ?embed=1. The tool then owns the
// lessons, so the editor's own Lessons button and lesson keeper step aside, and the bridge talks to the tool.

/**
 * Origins allowed to drive the editor through the bridge: Orion's lesson tool, its Cloudflare previews and,
 * for development, any page on this computer.
 * @param {string} origin a message's origin
 * @returns {boolean} whether that page may use the bridge
 */
const isAllowedOrigin = origin =>
    origin === 'https://videogames.orionliveware.com' ||
    /^https:\/\/([a-z0-9-]+\.)?orion-learn-to-make-video-games\.pages\.dev$/.test(origin) ||
    /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?$/.test(origin);

const isEmbedded = () => {
    try {
        return window.parent !== window && new URLSearchParams(location.search).has('embed');
    } catch (e) {
        return false;
    }
};

export {
    isAllowedOrigin,
    isEmbedded
};
