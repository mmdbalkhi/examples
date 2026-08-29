(define (abs n)
  (if (> n 0) n (- n)))

(define eps 0.000000000001)

(define (newton x n)
  (if (< (abs (- (* x x) n)) eps)
      x
      (let ((improved (/ (+ x (/ n x)) 2)))
        (newton improved n))))

(define (sqrt n)
  (let ((initial-guess (/ n 2)))
    (newton initial-guess n)))

(sqrt 4)
(sqrt 9)
(sqrt 2)
