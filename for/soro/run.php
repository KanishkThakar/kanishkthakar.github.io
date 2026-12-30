<?php
require '/wordpress/wp-load.php'; require '/test/shim.php';
ob_start();
$key = get_option('soro_api_key'); if (!$key) { $key = 'soro_test'; update_option('soro_api_key', $key); }
$desc = 'DESCRIPTION-FROM-SORO: how to repot a fern in five steps.';
$r = new WP_REST_Request('POST', '/soro/v1/publish');
$r->set_header('X-Soro-Key', $key); $r->set_header('Content-Type', 'application/json');
$r->set_body(json_encode(['title' => 'Repotting a fern', 'content' => '<p>First paragraph of the article body, which is not the description.</p>', 'status' => 'publish', 'meta_description' => $desc, 'focus_keyword' => 'repot a fern', 'soro_article_id' => 'a' . time() . rand()]));
$res = rest_do_request($r); $id = $res->get_data()['post_id'] ?? 0;
global $wpdb; $row = $wpdb->get_row("SELECT description, focus_keyword FROM {$wpdb->prefix}aioseo_posts WHERE post_id = " . (int) $id);
echo "STATUS " . $res->get_status() . "\nMETA " . get_post_meta($id, '_aioseo_description', true) . "\nTABLE " . json_encode($row) . "\n";
global $wp_query, $post; query_posts(['p' => $id]); the_post(); 
echo "PAGE " . (function_exists("aioseo") ? aioseo()->meta->description->getDescription(get_post($id)) : "-") . "\nAIOSEO " . (defined("AIOSEO_VERSION") ? AIOSEO_VERSION : "none") . " WP " . get_bloginfo('version') . "\nEDIT " . json_encode($res->get_data()['edit_url']) . "\n";
$wp_query = new WP_Query(['p' => $id]); $GLOBALS['wp_the_query'] = $wp_query; $wp_query->the_post(); ob_start(); do_action('wp_head'); $h = ob_get_clean();
preg_match_all('/<meta (?:name="description"|property="og:description")[^>]*>/', $h, $m); echo "HTML " . implode("\n     ", $m[0]) . "\n";
// same article sent again, then one with no SEO fields, then a second plain check
$b = json_decode($r->get_body(), true); $r->set_body(json_encode($b)); $again = rest_do_request($r)->get_data(); echo "AGAIN " . json_encode([$again['post_id'] === $id, $again['duplicate'] ?? false]) . "\n";
$r2 = new WP_REST_Request('POST', '/soro/v1/publish'); $r2->set_header('X-Soro-Key', $key); $r2->set_header('Content-Type', 'application/json'); $r2->set_body(json_encode(['title' => 'No SEO fields', 'content' => '<p>Text.</p>', 'status' => 'draft'])); echo "PLAIN " . rest_do_request($r2)->get_status() . "\n"; echo "ID $id\n";
