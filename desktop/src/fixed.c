// ui's host handle is opaque. Find our own X11 client by PID, even under a reparenting WM.
#if __has_include(<xcb/xcb.h>)
#include <stdlib.h>
#include <unistd.h>
#include <xcb/xcb.h>

static const char xcb_lib[] __attribute__((used, section(".blood.deplibs"), aligned(1))) = "xcb";

static xcb_atom_t atom(xcb_connection_t *c, const char *name, uint16_t n) {
    xcb_intern_atom_reply_t *r = xcb_intern_atom_reply(c, xcb_intern_atom(c, 1, n, name), NULL);
    xcb_atom_t a = r ? r->atom : 0;
    free(r);
    return a;
}

void marrow_fix_x11(void) {
    int screen;
    xcb_connection_t *c = xcb_connect(NULL, &screen);
    if (xcb_connection_has_error(c)) goto done;
    xcb_screen_iterator_t it = xcb_setup_roots_iterator(xcb_get_setup(c));
    while (screen-- > 0 && it.rem) xcb_screen_next(&it);
    xcb_atom_t pid = atom(c, "_NET_WM_PID", 11);
    if (!it.rem || !pid) goto done;
    xcb_window_t root = it.data->root;
    xcb_atom_t list = atom(c, "_NET_CLIENT_LIST", 16);
    xcb_get_property_reply_t *clients = list ? xcb_get_property_reply(c,
        xcb_get_property(c, 0, root, list, XCB_ATOM_WINDOW, 0, 4096), NULL) : NULL;
    xcb_query_tree_reply_t *tree = xcb_query_tree_reply(c, xcb_query_tree(c, root), NULL);
    for (int pass = 0; pass < 2; ++pass) {
        if (pass ? !tree : !clients) continue;
        int n = pass ? xcb_query_tree_children_length(tree) : xcb_get_property_value_length(clients) / 4;
        xcb_window_t *wins = pass ? xcb_query_tree_children(tree) : xcb_get_property_value(clients);
        while (n-- > 0) {
            xcb_window_t w = wins[n];
            xcb_get_property_reply_t *r = xcb_get_property_reply(c,
                xcb_get_property(c, 0, w, pid, XCB_ATOM_CARDINAL, 0, 1), NULL);
            int ours = r && xcb_get_property_value_length(r) == 4 &&
                *(uint32_t *)xcb_get_property_value(r) == (uint32_t)getpid();
            free(r);
            if (!ours) continue;
            xcb_get_geometry_reply_t *g = xcb_get_geometry_reply(c, xcb_get_geometry(c, w), NULL);
            if (!g) continue;
            // ICCCM PMinSize | PMaxSize. The server reports pixels, including display scaling.
            uint32_t hints[18] = { [0] = (1u << 4) | (1u << 5), [5] = g->width, g->height, g->width, g->height };
            free(g);
            xcb_void_cookie_t set = xcb_change_property_checked(c, XCB_PROP_MODE_REPLACE, w, XCB_ATOM_WM_NORMAL_HINTS,
                                XCB_ATOM_WM_SIZE_HINTS, 32, 18, hints);
            free(xcb_request_check(c, set));
            goto found;
        }
    }
found:
    free(tree);
    free(clients);
done:
    xcb_disconnect(c);
}

#else
void marrow_fix_x11(void) {}
#endif
