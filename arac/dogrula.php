<?php require $argv[1]; $d=json_decode(file_get_contents($argv[2]),true); $e=gundemDogrula($d); echo $e?implode("\n",$e):"GECERLI", "\n";
