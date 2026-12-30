<?php
// Test-only: MySQL's LAST_INSERT_ID(x) returns x. SQLite has no such function.
function find_pdo($o, $d = 0, &$seen = []) {
  if ($o instanceof PDO && strpos(get_class($o), 'WP_') !== 0) return $o;
  if (!is_object($o) || $d > 5 || isset($seen[spl_object_id($o)])) return null;
  $seen[spl_object_id($o)] = 1;
  for ($c = new ReflectionObject($o); $c; $c = $c->getParentClass())
    foreach ($c->getProperties() as $p) { if ($p->isStatic()) continue; $p->setAccessible(true); if (!$p->isInitialized($o)) continue;
      $r = find_pdo($p->getValue($o), $d + 1, $seen); if ($r) return $r; }
  return null;
}
global $wpdb; $pdo = find_pdo($wpdb);
try { $f = function ($x = 0) { return $x; };
  $ok = $pdo ? (method_exists($pdo, 'createFunction') ? $pdo->createFunction('LAST_INSERT_ID', $f) : $pdo->sqliteCreateFunction('LAST_INSERT_ID', $f)) : 'no pdo';
  file_put_contents('/test/shim.txt', json_encode([$pdo ? get_class($pdo) : null, $ok]));
} catch (\Throwable $e) { file_put_contents('/test/shim.txt', get_class($e) . ' ' . $e->getMessage() . ' ' . ($pdo ? get_class($pdo) : 'none')); }
