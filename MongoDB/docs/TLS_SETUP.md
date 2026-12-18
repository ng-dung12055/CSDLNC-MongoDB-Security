# TLS setup cho local MongoDB Security Lab

## Mô hình tin cậy

`npm run lab:certs` tạo một CA cục bộ và server certificate chỉ cho lab:

```text
Local Lab CA (ca.crt, ca.key)
  └── MongoDB server certificate (server.crt, server.key, server.pem)
      SAN: mongodb, localhost, 127.0.0.1
```

CA private key, server private key, PEM và local KMS key nằm trong các thư mục bị `.gitignore`. Không dùng chúng cho production.

## Sinh certificate

```powershell
npm run lab:certs
```

Script ưu tiên biến `OPENSSL_BIN`; trên Windows nó tự tìm OpenSSL của Git for Windows. Certificate được tạo bằng RSA-3072/SHA-256, server certificate có `serverAuth` và SAN phù hợp cả kết nối từ host lẫn service name Docker.

Các tệp runtime:

- `certs/generated/ca.crt`: CA trust anchor client được phép dùng.
- `certs/generated/server.pem`: server certificate + private key, mount read-only vào container.
- `certs/generated/ca.key`, `server.key`: private keys, không commit.
- `keys/generated/local-master-key.bin`: key 96 byte cho local KMS của C4, không thuộc TLS.

## MongoDB server

C3/C4 dùng:

```yaml
net:
  tls:
    mode: requireTLS
    certificateKeyFile: /etc/mongodb/tls/server.pem
    CAFile: /etc/mongodb/tls/ca.crt
    allowConnectionsWithoutCertificates: true
```

`requireTLS` làm kết nối plaintext bị từ chối. `allowConnectionsWithoutCertificates: true` chọn server-authenticated TLS (client vẫn kiểm tra server CA/hostname), không phải mutual TLS/X.509 client authentication. SEC10 kiểm tra đường thất bại plaintext này.

## Node.js client

Driver nhận đồng thời:

```text
mongodb://...@127.0.0.1:27017/?tls=true&authSource=secure_hr_db
tlsCAFile=certs/generated/ca.crt
```

Không bật `tlsAllowInvalidCertificates`, `tlsAllowInvalidHostnames` hay `tlsInsecure`. SEC11 chỉ PASS khi CA và hostname/IP được xác minh.

## mongosh từ container

```powershell
docker exec -it mongodb-security-c4 mongosh --host localhost --tls --tlsCAFile /etc/mongodb/tls/ca.crt -u lab_root -p --authenticationDatabase admin
```

Nhập mật khẩu từ `.env` khi được hỏi; không đưa password vào lịch sử shell.

## Production

CA tự ký và local key trong project chỉ phục vụ thực nghiệm. Production cần CA/PKI do tổ chức quản lý, lifecycle/rotation/revocation, secret store và KMS/HSM phù hợp. Không copy private key lab sang deployment khác.
