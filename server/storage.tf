resource "aws_s3_bucket" "documents" {
  bucket_prefix = "bala-dharmaraju-claimdesk-documents-"

  tags = {
    Owner   = "Bala Dharmaraju"
    purpose = "claim documents"
  }
}

output "documents_bucket" {
  description = "Name of the bucket for claim documents"
  value       = aws_s3_bucket.documents.bucket
}