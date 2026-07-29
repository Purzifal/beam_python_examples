<?php
// The short code and state are single use credentials, so the page must not be
// cached by browsers or proxies, and must not be indexed or leaked as a referrer
header('Cache-Control: no-store');
header('Referrer-Policy: no-referrer');
header('X-Robots-Tag: noindex, nofollow');
header('X-Content-Type-Options: nosniff');
header("Content-Security-Policy: default-src 'none'; img-src 'self'; style-src 'self' https://fonts.googleapis.com; font-src https://fonts.gstatic.com");

// Only accept the characters the authorization server can send, anything else
// is treated as missing rather than shown back to the user
$code = isset($_GET['code']) ? $_GET['code'] : '';
$state = isset($_GET['state']) ? $_GET['state'] : '';
if (!preg_match('/^[A-Za-z0-9._~-]{1,128}$/', $code)) {
    $code = '';
}
if (!preg_match('/^[A-Za-z0-9._~-]{1,128}$/', $state)) {
    $state = '';
}
?>
<!DOCTYPE html>
<html>
  <head>
    <title>Beam Authentication Shortcode</title>
    <link rel="stylesheet" href="style.css">
   <link href='//fonts.googleapis.com/css?family=Orbitron' rel='stylesheet'>
  </head>
  <body>

    <div class="content">
      <img class="logo" src="/images/beam.png">
<?php if ($code === '') { ?>
      <div class="code">No shortcode</div>
      <div class="hint">No valid shortcode was provided, please start the authentication from the app again</div>
<?php } else { ?>
      <div class="code"><?php echo htmlspecialchars($code, ENT_QUOTES, 'UTF-8'); ?></div>
      <div class="hint">Please copy the above shortcode in full and paste it into the app<br> This will allow it to connect to communicate with Beam's services</div>
<?php if ($state !== '') { ?>
      <div class="hint">State: <?php echo htmlspecialchars($state, ENT_QUOTES, 'UTF-8'); ?></div>
<?php } ?>
<?php } ?>
    </div>
  </body>
</html>
